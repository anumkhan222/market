def business_helper(business) -> dict:
    return {
        "id": str(business["_id"]),
        "business_name": business["business_name"],
        "description": business["description"],
        "owner_name": business["owner_name"],
        "user_id": str(business["user_id"]),
        "phone_number": business["phone_number"],
    }
