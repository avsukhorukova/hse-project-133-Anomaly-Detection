from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas import (
    InfoResponse,
    PredictionRequest,
    PredictionResponse,
    HealthResponse
)
from fastapi import Query
from app.schemas import HistoryItem
from app.services import get_history

from app.database import get_db
from app.services import create_prediction
from fastapi import HTTPException
from app.auth import authenticate, create_token, verify_token
from app.schemas import LoginRequest, TokenResponse

from app.services import delete_prediction
from app.schemas import DeleteResponse
from app.schemas import ErrorResponse

# Создадим маршрутизатор для нашего сервиса
router = APIRouter()

# Вернём основную информацию о нашем сервисе
@router.get("/info", response_model=InfoResponse)
def get_info():
    return InfoResponse(
        name="Network Anomaly Detection",
        description="Сервис обнаружения атак в сетевом трафике",
        model="KNN"
    )

# Проверим готовность сервиса
@router.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok")

# Получим предсказание и сохраним его в истории
@router.post("/forward", response_model=PredictionResponse)
def forward(
    data: PredictionRequest,
    db: Session = Depends(get_db)
):
    return create_prediction(data, db)

@router.get(
    "/history",
    response_model=list[HistoryItem],
    dependencies=[Depends(verify_token)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Отсутствует или недействителен JWT-токен"
        }
    }
)
def history(
    prediction: int | None = Query(default=None, ge=0, le=1),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    return get_history(db, prediction, limit, offset)

# Получим токен после проверки логина и пароля
@router.post(
    "/token",
    response_model=TokenResponse,
    description=(
        "Введите логин и пароль администратора из файла .env. "
        "Скопируйте полученный access_token и вставьте его "
        "в поле Authorize без префикса Bearer. "
        "Срок действия токена составляет 1 час."
    ),
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Неверный логин или пароль"
        }
    }
)
def login(data: LoginRequest):
    if not authenticate(data.username, data.password):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    return TokenResponse(
        access_token=create_token(data.username)
    )

# Удалим запись из истории
@router.delete(
    "/history",
    response_model=DeleteResponse,
    dependencies=[Depends(verify_token)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Отсутствует или недействителен JWT-токен"
        },
        404: {
            "model": ErrorResponse,
            "description": "Предсказание не найдено"
        }
    }
)
def delete_history(
    prediction_id: int = Query(ge=1),
    db: Session = Depends(get_db)
):
    if not delete_prediction(db, prediction_id):
        raise HTTPException(
            status_code=404,
            detail="Prediction not found"
        )

    return DeleteResponse(deleted_id=prediction_id)