from fastapi import HTTPException, status
from bson import ObjectId
from bson.errors import InvalidId

from app.database import cart_collection, product_collection
from app.models.cart_model import cart_item_helper
from app.models.product_model import product_helper
from app.schemas.cart_schema import SyncCartSchema
from app.utils.embedding_utils import average_embedding
from app.utils.vector_search import vector_search

SUGGESTION_LIMIT = 6
MIN_SUGGESTION_SCORE = 0.3  # below this, a product isn't relevant enough to suggest


def _to_object_id(id_str: str, label: str = "ID") -> ObjectId:
    try:
        return ObjectId(id_str)
    except InvalidId:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid {label}")


async def _build_cart_response(items: list, business_id_filter: str | None = None):
    """
    Turns the raw stored items ({product_id, business_id, quantity}) into
    the full response with live product details nested under "product",
    plus a "suggestions" list based on embedding similarity to what's in
    the cart (not category matching - a product can be suggested even if
    it's tagged with a totally different category, as long as it's
    semantically similar).
    If business_id_filter is given, only that store's items are returned.
    """
    if business_id_filter:
        filter_obj_id = _to_object_id(business_id_filter, "business ID")
        items = [i for i in items if i.get("business_id") == filter_obj_id]

    items_response = []
    cart_product_ids = []
    cart_embeddings = []

    for item in items:
        if "product_id" not in item:
            continue  # skip corrupted/old-format entries
        product = await product_collection.find_one({"_id": item["product_id"]})
        if not product:
            continue  # product was deleted after being added to cart, skip it

        items_response.append(cart_item_helper(product, item["quantity"]))
        cart_product_ids.append(product["_id"])
        if product.get("embedding"):
            cart_embeddings.append(product["embedding"])

    total = round(sum(i["subtotal"] for i in items_response), 2)

    suggestions = []
    if cart_embeddings:
        # one "taste" vector representing everything currently in the cart
        query_embedding = average_embedding(cart_embeddings)

        similar_products = await vector_search(
            query_embedding,
            limit=SUGGESTION_LIMIT,
            exclude_ids=cart_product_ids,
            min_score=MIN_SUGGESTION_SCORE,
        )
        suggestions = [product_helper(product) for product in similar_products]

    return {"items": items_response, "total": total, "suggestions": suggestions}


async def manage_cart_controller(business_id: str | None, data: SyncCartSchema | None, current_user):
    """
    One endpoint for everything:
    - no `data` in the request -> just returns the current cart
      (the whole cart, or one store's items if business_id is given)
    - `data` given -> replaces that store's cart items with exactly what
      was sent (adds new ones, updates quantity for existing ones, and
      drops anything that isn't in the list anymore - that's how you
      delete an item or clear a store's items).

    A cart can only hold products from ONE business at a time. If it
    already has items from a different store, trying to add items for a
    new store is rejected - the user has to clear their cart first.
    """
    cart = await cart_collection.find_one({"user_id": current_user["_id"]})
    existing_items = cart["items"] if cart else []

    if data is None:
        # read-only: just return the current state
        return await _build_cart_response(existing_items, business_id)

    if not business_id:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "business_id is required when sending cart items",
        )

    business_obj_id = _to_object_id(business_id, "business ID")

    # every item currently in the cart that belongs to some OTHER store
    other_stores_items = [i for i in existing_items if i.get("business_id") != business_obj_id]

    # a cart can only ever hold items from ONE business at a time. If it
    # already has items from a different store and the user is trying to
    # add/keep items for this store, block it - they have to clear their
    # cart first. (An empty `items` list is still allowed through, since
    # that's just "clear this store's items" and doesn't conflict with
    # anything.)
    if other_stores_items and data.items:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Your cart already has products from another business. "
            "Clear your cart before adding products from a different business.",
        )

    # rebuild this store's items from exactly what the frontend sent
    this_store_items = []
    for item in data.items:
        product_obj_id = _to_object_id(item.product_id, "product ID")
        product = await product_collection.find_one({"_id": product_obj_id})
        if not product:
            continue  # ignore a bad/deleted product id instead of failing everything

        # make sure this product actually belongs to the business_id being
        # submitted - otherwise someone could sneak a different store's
        # product into the cart just by passing the "wrong" business_id
        if product["business_id"] != business_obj_id:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"Product '{product['name']}' does not belong to this business",
            )

        this_store_items.append(
            {
                "product_id": product_obj_id,
                "business_id": business_obj_id,
                "quantity": item.quantity,
            }
        )

    final_items = other_stores_items + this_store_items

    await cart_collection.update_one(
        {"user_id": current_user["_id"]},
        {"$set": {"items": final_items}},
        upsert=True,
    )

    return await _build_cart_response(final_items, business_id)
