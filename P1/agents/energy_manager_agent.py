from spade.agent import Agent
from spade.behaviour import PeriodicBehaviour, OneShotBehaviour
from spade.message import Message
import pandas as pd
import joblib
import random

PARKING_NEED = 200  # kW minimum nécessaire

class EnergyManagerAgent(Agent):
    def __init__(self, jid, password, model_path="energy_regressor.pkl"):
        super().__init__(jid, password)
        self.temperature = 25.0   # valeur par défaut
        self.clouds = 40.0        # valeur par défaut
        self.real_solar = None
        self.predicted_solar = None

        self.model = joblib.load(model_path)
        print("[ENERGY MANAGER] 🤖 Modèle de régression chargé ✅")

    async def setup(self):
        print("[ENERGY MANAGER] 🔋 Démarré (ML + Grid mode)")

        # ==================== Envoi automatique de l'énergie initiale ====================
        self.add_behaviour(self.SendInitialEnergy())

        # ==================== Comportement périodique pour mises à jour ====================
        self.add_behaviour(self.HandleEnergyBehaviour(period=6000))

    # ==================== Prédiction solaire ====================
    def predict_solar(self):
        X = pd.DataFrame([{"temperature": self.temperature, "cloud_cover": self.clouds}])
        predicted_kw = self.model.predict(X)[0]
        self.predicted_solar = predicted_kw
        return predicted_kw

    # ==================== Comportement OneShot pour envoyer énergie initiale ====================
    class SendInitialEnergy(OneShotBehaviour):
        async def run(self):
            predicted_kw = self.agent.predict_solar()
            print(f"[ENERGY MANAGER] 🔮 Envoi énergie initiale aux parkings = {predicted_kw:.2f} kW")

            parkings = ["parking_manager_p1@localhost",
                        "parking_manager_p2@localhost",
                        "parking_manager_p3@localhost"]
            for p in parkings:
                msg = Message(to=p)
                msg.set_metadata("type", "INITIAL_ENERGY")
                msg.body = str(predicted_kw)
                await self.send(msg)

    # ==================== Comportement périodique ====================
    class HandleEnergyBehaviour(PeriodicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=5)
            if not msg:
                return

            # WEATHER MESSAGE
            if msg.metadata.get("type") == "weather":
                temp, clouds = msg.body.split(",")
                self.agent.temperature = float(temp)
                self.agent.clouds = float(clouds)
                predicted_kw = self.agent.predict_solar()
                print(f"[ENERGY MANAGER] 🔮 Production solaire prédite (ML) = {predicted_kw:.2f} kW")

            # SOLAR MESSAGE (production réelle)
            elif msg.metadata.get("type") == "solar_production":
                self.agent.real_solar = float(msg.body)
                print(f"[ENERGY MANAGER] ☀️ Production réelle = {self.agent.real_solar:.2f} kW")

            # Prendre décision et envoyer au GRID
            if self.agent.predicted_solar is not None:
                decision = self.agent.make_energy_decision()
                real_kw = self.agent.real_solar if self.agent.real_solar is not None else 0
                predicted_kw = self.agent.predicted_solar if self.agent.predicted_solar is not None else 0

                grid_msg = Message(to="grid_p1@localhost")
                grid_msg.set_metadata("type", "energy_decision")
                grid_msg.body = f"{decision},{real_kw:.2f},{predicted_kw:.2f}"
                await self.send(grid_msg)

                print(f"[ENERGY MANAGER] ⚡ Décision énergétique : {decision}")
                print(f"[ENERGY MANAGER] 📤 Décision envoyée au GRID | Réelle={real_kw:.2f} kW | Prédite={predicted_kw:.2f} kW")

    # ==================== Décision énergétique ====================
    def make_energy_decision(self):
        if self.predicted_solar is None:
            return "ENERGY_OK"

        solar_value = self.predicted_solar
        if solar_value > PARKING_NEED:
            return "SELL_TO_GRID"
        elif solar_value < PARKING_NEED:
            return "BUY_FROM_GRID"
        else:
            return "ENERGY_OK"
