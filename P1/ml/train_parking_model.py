import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

DATASET_PATH = "../data/parking_ml_dataset.csv"
MODEL_DIR = "../models"

df = pd.read_csv(DATASET_PATH)

energy_encoder = LabelEncoder()
action_encoder = LabelEncoder()

df["energy_state_encoded"] = energy_encoder.fit_transform(df["energy_state"])
df["action_encoded"] = action_encoder.fit_transform(df["action"])

X = df[
    ["occupancy_rate", "solar_power", "cloud_cover", "temperature", "energy_state_encoded"]
]
y = df["action_encoded"]

model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X, y)

os.makedirs(MODEL_DIR, exist_ok=True)

joblib.dump(model, f"{MODEL_DIR}/parking_ml_model.pkl")
joblib.dump(energy_encoder, f"{MODEL_DIR}/energy_encoder.pkl")
joblib.dump(action_encoder, f"{MODEL_DIR}/action_encoder.pkl")

print("✅ Modèle ML entraîné avec succès")
