from app.models.product_model import product_helper


def cart_item_helper(product, quantity: int) -> dict:

    return {
        "product": product_helper(product),
        "quantity": quantity,
        "subtotal": round(product["price"] * quantity, 2),
    }
