from fastapi import FastAPI, HTTPException, status, Request
from pydantic import BaseModel
from datetime import datetime, UTC

app = FastAPI()

promo_codes_db = {
    "SUMMER25": {
        "code": "SUMMER25",
        "discount_rate": 0.15,
        "max_budget": 50000000,
        "is_active": True
    },
    "WELCOME50": {
        "code": "WELCOME50",
        "discount_rate": 0.50,
        "max_budget": 10000000,
        "is_active": False
    }
}

class PromoInternal(BaseModel):
    code: str
    discount_rate: float
    max_budget: int
    is_active: bool


class PromoPublic(BaseModel):
    code: str
    discount_rate: float

class ErrorResponse(BaseModel):
    statusCode: int
    data: None = None
    error: str
    message: str
    timestamp: datetime
    path: str


@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):

    return {
        "statusCode": exc.status_code,
        "data": None,
        "error": str(exc.detail),
        "message": "Request Error",
        "timestamp": datetime.now(UTC),
        "path": request.url.path,
    }


@app.get(
    "/promos/{code}",
    response_model=PromoPublic,
    status_code=status.HTTP_200_OK
)
def get_promo(code: str):

    promo = promo_codes_db.get(code)

    if not promo:
        raise HTTPException(
            status_code=404,
            detail="Promo code does not exist"
        )

    if not promo["is_active"]:
        raise HTTPException(
            status_code=400,
            detail="Promo code has expired"
        )

    internal = PromoInternal(**promo)

    return internal