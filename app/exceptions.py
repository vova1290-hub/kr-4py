from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.schemas import ErrorResponse

class CustomExceptionA(Exception):
    def __init__(self, message: str = "Custom Exception A occurred"):
        self.message = message
        super().__init__(self.message)

class CustomExceptionB(Exception):
    def __init__(self, message: str = "Resource not found"):
        self.message = message
        super().__init__(self.message)

def register_exception_handlers(app):
    
    @app.exception_handler(CustomExceptionA)
    async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponse(
                status_code=400,
                error_type="CustomExceptionA",
                message=exc.message
            ).dict()
        )
    
    @app.exception_handler(CustomExceptionB)
    async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponse(
                status_code=404,
                error_type="CustomExceptionB",
                message=exc.message
            ).dict()
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        errors = []
        for error in exc.errors():
            errors.append(f"{'.'.join(str(loc) for loc in error['loc'])}: {error['msg']}")
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=ErrorResponse(
                status_code=422,
                error_type="ValidationError",
                message="Data validation failed",
                details="; ".join(errors)
            ).dict()
        )