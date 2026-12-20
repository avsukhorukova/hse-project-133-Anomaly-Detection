import joblib
import pandas as pd
from pathlib import Path

from app.schemas import PredictionRequest, PredictionResponse

# Загрузим ранее сохранённую модель
MODEL_PATH = Path(__file__).resolve().parents[1] / "artifacts" / "model.joblib"

artifact = joblib.load(MODEL_PATH)

model = artifact["model"]
threshold = artifact["threshold"]
features = artifact["features"]


def predict(data: PredictionRequest) -> PredictionResponse:
    # Приведём входные данные к нужному формату
    df = pd.DataFrame([data.model_dump()], columns=features)
    # Получим вероятность атаки
    attack_index = list(model.classes_).index(1)
    probability = float(model.predict_proba(df)[0, attack_index])

    # Определим класс с учётом нашего порога
    prediction = int(probability >= threshold)

    return PredictionResponse(
        prediction=prediction,
        traffic_type="attack" if prediction == 1 else "normal",
        attack_probability=probability,
        threshold=threshold
    )