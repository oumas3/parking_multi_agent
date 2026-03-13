from spade.agent import Agent
from spade.behaviour import PeriodicBehaviour
from spade.message import Message

BASE_POWER = 200        # kW max
OPTIMAL_TEMP = 25       # °C (rendement optimal)


class SolarAgent(Agent):

    class HandleWeather(PeriodicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=10)

            if not msg or msg.metadata.get("type") != "weather":
                return

            # ----- Météo reçue -----
            temp, cloud = map(float, msg.body.split(","))

            # ----- Calcul production réelle -----
            cloud_factor = max(0.0, 1 - cloud / 100)
            temp_factor = max(0.7, 1 - abs(temp - OPTIMAL_TEMP) * 0.01)
            production = BASE_POWER * cloud_factor * temp_factor
            self.agent.current_production = round(production, 2)

            print(
                f"[SOLAR] ☀️ Production réelle calculée = "
                f"{self.agent.current_production} kW "
                f"(Temp={temp}°C | Nuages={cloud}%)"
            )

            # ----- Envoi au EnergyManager -----
            msg_energy = Message(to="energy_manager_p1@localhost")
            msg_energy.set_metadata("type", "solar_production")
            msg_energy.body = str(self.agent.current_production)
            await self.send(msg_energy)

    async def setup(self):
        self.current_production = BASE_POWER
        # <- exécute toutes les 15 secondes
        self.add_behaviour(self.HandleWeather(period=6000))
        print("[SOLAR] 🌞 Démarré (basé sur météo réelle)")
