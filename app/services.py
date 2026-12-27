from sqlalchemy.orm import Session
from app.models import Prediction
from app.schemas import PredictionRequest, PredictionResponse
from app.ml import predict
from sqlalchemy import select


# Получим предсказание и сохраним результат в БД
def create_prediction(
    data: PredictionRequest, db: Session
) -> PredictionResponse:
    result = predict(data)

    record = Prediction(
        input_data=data.model_dump(),
        prediction=result.prediction,
        probability=result.attack_probability,
        threshold=result.threshold,
        model_version="knn-v1"
    )

    db.add(record)
    db.commit()

    return result

# Получим историю предсказаний из БД
def get_history(
    db: Session,
    prediction: int | None,
    limit: int,
    offset: int
):
    query = select(Prediction)

    # При необходимости отфильтруем предсказания по классу
    if prediction is not None:
        query = query.where(Prediction.prediction == prediction)

    query = query.order_by(Prediction.id.desc())
    query = query.offset(offset).limit(limit)

    return db.scalars(query).all()

# Удалим предсказание из истории по его ID
def delete_prediction(db: Session, prediction_id: int) -> bool:
    record = db.get(Prediction, prediction_id)

    if record is None:
        return False

    db.delete(record)
    db.commit()
    return True