def product_helper(product) -> dict:
    return {
        "id": str(product["_id"]),
        "name": product["name"],
        "description": product["description"],
        "category": product["category"],
        "price": product["price"],
        "photo": product.get("photo"),
        "seller_id": str(product["seller_id"]),
        "business_id": str(product["business_id"]),
    }
