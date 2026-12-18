from fastapi import FastAPI
from fastapi import HTTPException

import pandas as pd
from pydantic import BaseModel
from sklearn.preprocessing import LabelEncoder,StandardScaler
import pickle
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
model_path = BASE_DIR / 'Models' / 'randomforest-model.pkl'
with model_path.open('rb') as model_file:
    model = pickle.load(model_file)

df = pd.read_csv(BASE_DIR / 'Dataset' / 'karnataka_crop_dataset_V2.csv')
df = df.drop(columns=['district'])
le_soil = LabelEncoder()
le_season = LabelEncoder()
le_region = LabelEncoder()
le_label = LabelEncoder()

df['soil_type'] = le_soil.fit_transform(df['soil_type'])
df['season'] = le_season.fit_transform(df['season'])
df['region'] = le_region.fit_transform(df['region'])
df['label'] = le_label.fit_transform(df['label'])

scaler = StandardScaler()
df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']] = scaler.fit_transform(df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']])

class CropInput(BaseModel):
    nitrogen: float
    phosphorus: float
    potassium: float
    temperature: float
    humidity: float
    ph: float
    rainfall: float
    soil_type: str
    season: str
    region: str

app = FastAPI()

@app.post('/predict_crop')
def predict_crop(input_data: CropInput):
    input_df = pd.DataFrame([input_data.model_dump()]).rename(columns={
        'nitrogen': 'N',
        'phosphorus': 'P',
        'potassium': 'K',
    })

    try:
        input_df['soil_type'] = le_soil.transform(input_df['soil_type'])
        input_df['season'] = le_season.transform(input_df['season'])
        input_df['region'] = le_region.transform(input_df['region'])
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid categorical value: {e}")

    num_cols = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
    input_df[num_cols] = scaler.transform(input_df[num_cols])

    prediction = model.predict(input_df)
    return {'predicted_crop': le_label.inverse_transform(prediction)[0]}

