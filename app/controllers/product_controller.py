from fastapi import HTTPException, status, UploadFile
from bson import ObjectId
from bson.errors import InvalidId

from app.database import product_collection, business_collection
from app.models.product_model import product_helper
from app.schemas.product_schema import ProductCreateSchema, ProductUpdateSchema
from app.utils.cloudinary_uploader import upload_product_photo
from app.utils.embedding_utils import generate_embedding, build_product_text, top_similar
from app.utils.pagination import build_pagination_meta, paginate_list
from app.utils.vector_search import vector_search


MIN_SEARCH_SCORE = 0.3

def _to_object_id(product_id: str) -> ObjectId:
    try:
        return ObjectId(product_id)
    except InvalidId:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid product ID")


async def create_product_controller(data: ProductCreateSchema, photo: UploadFile, current_user):
    business = await business_collection.find_one({"user_id": current_user["_id"]})
    if not business:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "You need to create a business before adding products",
        )

    photo_url = upload_product_photo(photo)

    new_product = {
        "name": data.name,
        "description": data.description,
        "category": data.category,
        "price": data.price,
        "photo": photo_url,
        "seller_id": current_user["_id"],
        "business_id": business["_id"],
        "embedding": generate_embedding(build_product_text(data.name, data.category, data.description)),
    }
    result = await product_collection.insert_one(new_product)
    created_product = await product_collection.find_one({"_id": result.inserted_id})
    return product_helper(created_product)

async def search_products_controller(
    query: str, business_id: str | None = None, page: int = 1, limit: int = 10
):

    business_obj_id = _to_object_id(business_id) if business_id else None
    query_embedding = generate_embedding(query)


    pool_size = page * limit

    results = await vector_search(
        query_embedding,
        limit=pool_size,
        business_id=business_obj_id,
        min_score=MIN_SEARCH_SCORE,
    )

    products = [product_helper(product) for product in results]
    return paginate_list(products, page, limit)

async def get_products_controller(
    business_id: str,
    price: float | None = None,
    name: str | None = None,
    category: str | None = None,
    page: int = 1,
    limit: int = 10,
):
    query = {"business_id": _to_object_id(business_id)}

    if price is not None:
        query["price"] = price
    if name:
        # partial, case-insensitive match e.g. "aqua" finds "Aqua Water"
        query["name"] = {"$regex": name, "$options": "i"}
    if category:
        query["category"] = category

    total = await product_collection.count_documents(query)
    skip = (page - 1) * limit

    products = []
    async for product in product_collection.find(query).skip(skip).limit(limit):
        products.append(product_helper(product))

    return {"items": products, "pagination": build_pagination_meta(total, page, limit)}

async def get_product_by_id_controller(product_id: str):
    obj_id = _to_object_id(product_id)
    product = await product_collection.find_one({"_id": obj_id})
    if not product:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found")
    return product_helper(product)
 

async def update_product_controller(
    product_id: str,
    data: ProductUpdateSchema,
    photo: UploadFile | None,
    current_user,
):
    obj_id = _to_object_id(product_id)
    product = await product_collection.find_one({"_id": obj_id})
    if not product:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found")

    if product["seller_id"] != current_user["_id"]:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You don't own this product")

    update_data = {k: v for k, v in data.dict().items() if v is not None}

    if photo is not None and photo.filename:
        update_data["photo"] = upload_product_photo(photo)

    if update_data:

        if any(key in update_data for key in ("name", "description", "category")):
            final_name = update_data.get("name", product["name"])
            final_category = update_data.get("category", product["category"])
            final_description = update_data.get("description", product["description"])
            update_data["embedding"] = generate_embedding(
                build_product_text(final_name, final_category, final_description)
            )

        await product_collection.update_one({"_id": obj_id}, {"$set": update_data})

    updated_product = await product_collection.find_one({"_id": obj_id})
    return product_helper(updated_product)

async def delete_product_controller(product_id: str, current_user):
    obj_id = _to_object_id(product_id)
    product = await product_collection.find_one({"_id": obj_id})
    if not product:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found")

    if product["seller_id"] != current_user["_id"]:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You don't own this product")

    await product_collection.delete_one({"_id": obj_id})
    return {"message": "Product deleted successfully"}
