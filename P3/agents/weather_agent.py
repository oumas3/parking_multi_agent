from spade.agent import Agent
from spade.behaviour import PeriodicBehaviour
from spade.message import Message

import asyncio
import aiohttp
import os 

class WeatherAgent(Agent):

    class SendWeather(PeriodicBehaviour):
        async def run(self):
            API_KEY = os.environ["OPENWEATHER_API_KEY"]

            CITY = "Rabat"
            COUNTRY = "MA"

            url = (
                f"https://api.openweathermap.org/data/2.5/weather"
                f"?q={CITY},{COUNTRY}&appid={API_KEY}"
            )

            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(url) as response:
                        data = await response.json()

                        temperature = round(data["main"]["temp"] - 273.15, 2)
                        cloud_percentage = float(data["clouds"]["all"])

                        print(
                            f"[WEATHER AGENT] 🌍 {CITY} | "
                            f"{temperature}°C | Nuages {cloud_percentage}%"
                        )

                        # --------- SOLAR ----------
                        msg_solar = Message(to="solar_p3@localhost")
                        msg_solar.body = f"{temperature},{cloud_percentage}"
                        msg_solar.metadata = {"type": "weather"}
                        await self.send(msg_solar)

                        # --------- ENERGY ----------
                        msg_energy = Message(to="energy_manager_p3@localhost")
                        msg_energy.body = f"{temperature},{cloud_percentage}"
                        msg_energy.metadata = {"type": "weather"}
                        await self.send(msg_energy)

            except Exception as e:
                print(f"[WEATHER AGENT] ❌ Erreur API météo : {e}")

    async def setup(self):
        print("[WEATHER AGENT] 🌦️ Démarré (OpenWeather API)")
        # Période = 600 secondes (10 minutes)
        self.add_behaviour(self.SendWeather(period=6000))
