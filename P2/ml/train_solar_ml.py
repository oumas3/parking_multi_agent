# train_solar_ml.py
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import joblib

# Charger dataset
df = pd.read_csv("data/solar_dataset.csv")

X = df[['temperature', 'cloud_cover', 'hour_of_day']]
y = df['solar_power']

# Modèle ML
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)

# Sauvegarder le modèle
joblib.dump(model, "models/solar_ml_model.pkl")
print("✅ Modèle Solar ML entraîné et sauvegardé")
