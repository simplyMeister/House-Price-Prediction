from fastapi import FastAPI
from pydantic import BaseModel, Field
import joblib
import pandas as pd
import uvicorn
import tensorflow as tf
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model and scaler
model = None
scaler = None

try:
    if os.path.exists("house_price_model.h5") and os.path.exists("house_price_scaler.pkl"):
        model = tf.keras.models.load_model("house_price_model.h5")
        scaler = joblib.load("house_price_scaler.pkl")
        print("Model and scaler loaded successfully.")
    else:
        print("Model or scaler not found. Please run train_model.py first.")
except Exception as e:
    print(f"Error loading model: {e}")

class HouseFeatures(BaseModel):
    MedInc: float = Field(..., gt=0, description="Median Income")
    HouseAge: float = Field(..., gt=0, description="House Age in years")
    AveRooms: float = Field(..., gt=0, description="Average Rooms")
    AveBedrms: float = Field(..., gt=0, description="Average Bedrooms")
    Population: float = Field(..., gt=0, description="Population")
    AveOccup: float = Field(..., gt=0, description="Average Occupancy")
    Latitude: float 
    Longitude: float

@app.get("/")
def home():
    return {"message": "House Price Prediction API is running"}

@app.post("/predict")
def predict_price(features: HouseFeatures):
    if model is None or scaler is None:
        return {"error": "Model or scaler not loaded"}
    
    # Convert features to DataFrame
    data = pd.DataFrame([features.dict()])
    
    # Scale data
    data_scaled = scaler.transform(data)
    
    # Predict
    prediction = model.predict(data_scaled, verbose=0)
    
    # The target is in units of 100k, so multiply by 100000 for actual price
    estimated_price = float(prediction[0][0]) * 100000 
    
    return {"estimated_price": round(estimated_price, 2)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
