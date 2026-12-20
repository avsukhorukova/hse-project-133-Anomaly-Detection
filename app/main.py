from fastapi import FastAPI
from app.schemas import (
    InfoResponse,
    PredictionRequest,
    PredictionResponse,
    HealthResponse
)

from app.ml import predict
# Создадим приложение
app= FastAPI(
    title="Network Anomaly Detection",
    version="1.0.0"
)

# Вернём основную информацию о нашем сервисе
@app.get("/info", response_model=InfoResponse)
def get_info():
    return InfoResponse(
        name="Network Anomaly Detection",
        description="Сервис обнаружения атак в сетевом трафике",
        model="KNN"
    )

# Проверим готовность сервиса
@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok")

# Получим предсказание модели
@app.post("/forward", response_model=PredictionResponse)
def forward(data: PredictionRequest):
    return predict(data)