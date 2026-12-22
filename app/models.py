from datetime import datetime
from sqlalchemy import JSON, DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

# Опишем таблицу для хранения предсказаний
class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int]=mapped_column(Integer, primary_key=True)
    input_data: Mapped[dict[str, str | float]]= mapped_column(JSON)
    prediction: Mapped[int] = mapped_column(Integer)
    probability: Mapped[float] = mapped_column(Float)
    threshold: Mapped[float] = mapped_column(Float)
    model_version: Mapped[str] = mapped_column(String(50))

    create_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
        )
    