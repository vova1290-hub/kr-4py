from fastapi import FastAPI, status
from app.routers import products, users
from app.exceptions import register_exception_handlers, CustomExceptionA, CustomExceptionB
from app.schemas import User

app = FastAPI(title="FastAPI Control Work", version="1.0.0")

register_exception_handlers(app)

app.include_router(products.router)
app.include_router(users.router)

@app.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    return {"status": "ok"}

@app.get("/test/custom-exception-a")
def test_exception_a():
    raise CustomExceptionA("This is a test for CustomExceptionA")

@app.get("/test/custom-exception-b")
def test_exception_b():
    raise CustomExceptionB("This is a test for CustomExceptionB")

@app.post("/validate-user")
def validate_user(user: User):
    return {"message": "User is valid", "user": user}