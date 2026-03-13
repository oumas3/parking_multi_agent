import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import joblib

# 1️⃣ Charger le CSV
df = pd.read_csv("data/energy_dataset.csv")  # ton CSV préparé

# 2️⃣ Features et target
X = df[["temperature", "cloud_cover"]]
y = df["solar_power"]

# 3️⃣ Split train/test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 4️⃣ Créer le modèle de régression
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 5️⃣ Évaluer le modèle
y_pred = model.predict(X_test)
mse = mean_squared_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)
print(f"Mean Squared Error : {mse:.2f}")
print(f"R2 Score : {r2:.2f}")
print("Exemples de prédictions :", y_pred)

# 6️⃣ Sauvegarde du modèle
joblib.dump(model, "energy_regressor.pkl")
print("Modèle de régression sauvegardé ✅")
