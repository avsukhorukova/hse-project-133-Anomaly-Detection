from fastapi import FastAPI
from app.routes import router

# Создадим приложение
app = FastAPI(
    title="Network Anomaly Detection",
    version="1.0.0"
)

# Подключим маршруты
app.include_router(router)