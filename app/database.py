from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
client = AsyncIOMotorClient(settings.MONGO_URI)
database = client[settings.DATABASE_NAME]
user_collection = database.get_collection("users")
registration_otp_collection = database.get_collection("registration_otps")
product_collection = database.get_collection("products")
business_collection = database.get_collection("businesses")
cart_collection = database.get_collection("carts")

async def create_indexes():

    
    await business_collection.create_index("user_id", unique=True)

    await product_collection.create_index("business_id")
    await product_collection.create_index("category")
    
    await registration_otp_collection.create_index([("email", 1), ("purpose", 1)])
    await registration_otp_collection.create_index("expires_at", expireAfterSeconds=0)