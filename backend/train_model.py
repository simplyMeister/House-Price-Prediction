import pandas as pd
from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import joblib
import os
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense

def train():
    print("Loading dataset...")
    housing = fetch_california_housing(as_frame=True)
    X = housing.data
    y = housing.target

    print("Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Scaling data...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Save the scaler
    joblib.dump(scaler, "house_price_scaler.pkl")
    print("Scaler saved to house_price_scaler.pkl")

    print("Building Keras model...")
    model = Sequential([
        Dense(64, activation='relu', input_shape=(X_train.shape[1],)),
        Dense(32, activation='relu'),
        Dense(1)
    ])

    model.compile(optimizer='adam', loss='mse')

    print("Training model (this might take a few seconds)...")
    model.fit(X_train_scaled, y_train, epochs=50, batch_size=32, validation_split=0.1, verbose=0)

    mse = model.evaluate(X_test_scaled, y_test, verbose=0)
    print(f"Model trained. MSE: {mse}")

    print("Saving model...")
    model.save("house_price_model.h5")
    print("Model saved to house_price_model.h5")

if __name__ == "__main__":
    train()
