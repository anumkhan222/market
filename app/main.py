from fastapi import FastAPI,Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.routes import auth,product_routes, business_routes, cart_routes
from app.database import create_indexes
app = FastAPI(
    title="MarketHub API",
    description=(
        "A MarketHub REST API built with FastAPI and MongoDB. " 
    ),
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(product_routes.router)
app.include_router(business_routes.router)
app.include_router(cart_routes.router)

@app.on_event("startup")
async def on_startup():
    await create_indexes()


    
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "status_code": exc.status_code,
                "message": exc.detail,
            },
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):

    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": {
                "status_code": 422,
                "message": "Validation failed",
                "details": exc.errors(),
            },
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "status_code": 500,
                "message": "Something went wrong. Please try again later.",
            },
        },
    )