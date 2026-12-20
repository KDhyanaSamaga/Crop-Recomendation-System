"""FastAPI endpoints for crop recommendations."""

import pickle
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sklearn.preprocessing import LabelEncoder, StandardScaler


BASE_DIR = Path(__file__).resolve().parent
with (BASE_DIR / "Models" / "randomforest-model.pkl").open("rb") as model_file:
    model = pickle.load(model_file)

# Fit the same preprocessing transforms used to train the model.
training_data = pd.read_csv(BASE_DIR / "Dataset" / "karnataka_crop_dataset_V2.csv")
training_data = training_data.drop(columns=["district"])

region_encoder = LabelEncoder().fit(training_data["region"])
soil_type_encoder = LabelEncoder().fit(training_data["soil_type"])
season_encoder = LabelEncoder().fit(training_data["season"])
label_encoder = LabelEncoder().fit(training_data["label"])

numeric_columns = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
scaler = StandardScaler().fit(training_data[numeric_columns])

app = FastAPI()


class CropData(BaseModel):
    nitrogen: float
    phosphorus: float
    potassium: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float
    region: str
    soil_type: str
    season: str


@app.post("/predict_crop")
def predict_crop(crop: CropData):
    row = crop.model_dump()
    features = pd.DataFrame(
        [
            {
                "N": row["nitrogen"],
                "P": row["phosphorus"],
                "K": row["potassium"],
                "temperature": row["temperature"],
                "humidity": row["humidity"],
                "ph": row["ph"],
                "rainfall": row["rainfall"],
                "soil_type": row["soil_type"],
                "season": row["season"],
                "region": row["region"],
            }
        ]
    )

    try:
        features["region"] = region_encoder.transform(features["region"])
        features["soil_type"] = soil_type_encoder.transform(features["soil_type"])
        features["season"] = season_encoder.transform(features["season"])
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=f"Unsupported category: {exc}") from exc

    features[numeric_columns] = scaler.transform(features[numeric_columns])
    prediction = model.predict(features)
    return {"predicted_crop": label_encoder.inverse_transform(prediction)[0]}
