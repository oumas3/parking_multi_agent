import os
import json
import asyncio

from agents.entry_gate_agent import EntryGateAgent
from agents.vehicle_agent import VehicleAgent
from agents.parking_manager_agent import ParkingManagerAgent
from agents.energy_manager_agent import EnergyManagerAgent
from agents.solar_agent import SolarAgent
from agents.weather_agent import WeatherAgent
from agents.exit_agent import ExitAgent
from agents.ElectricityGridAgent import ElectricityGridAgent
from agents.spot_agent import SpotAgent

# =====================================================
# CONSTANTS
# =====================================================
CAPACITY_FILE = "data/parking_capacity_P3.json"
PARKING_JID = "parking_manager_p3@localhost"

# =====================================================
# RESET PARKING CAPACITY
# =====================================================
def reset_parking_capacity():
    os.makedirs("data", exist_ok=True)

    if not os.path.exists(CAPACITY_FILE):
        initial_capacity = {
            "capacity": 4,
            "vehicles_inside": {},
            "free_spots": [1, 2, 3, 4],
            "queue": []
        }

        with open(CAPACITY_FILE, "w") as f:
            json.dump(initial_capacity, f, indent=2)

        print("[P3] Capacité réinitialisée (4 places)")
    else:
        print("[P3] Capacité déjà initialisée, pas de reset")

# =====================================================
# MAIN
# =====================================================
async def main():
    reset_parking_capacity()

    # -------------------------
    # 1️⃣ Démarrage infrastructure
    # -------------------------
    entry_gate = EntryGateAgent("entry_gate_p3@localhost", "entry123")
    parking = ParkingManagerAgent("parking_manager_p3@localhost", "parking123")
    energy = EnergyManagerAgent("energy_manager_p3@localhost", "energy123")
    solar = SolarAgent("solar_p3@localhost", "solar123")
    weather = WeatherAgent("weather_p3@localhost", "weather123")
    exit_agent = ExitAgent("exit_agent_p3@localhost", "exit123")
    grid = ElectricityGridAgent("grid_p3@localhost", "grid123")

    spots = [
        SpotAgent(f"spot{i}_p3@localhost", "123")
        for i in range(1, 5)
    ]

    infrastructure_agents = [
        entry_gate,
        parking,
        exit_agent,
        grid,
        energy,
        solar,
        weather
    ] + spots

    # Démarrage de tous les agents infrastructure
    for agent in infrastructure_agents:
        await agent.start(auto_register=False)  # 🔹 Stable, sans host/port

    print("[MAIN] ✅ Infrastructure démarrée, parking prêt, tous les spots prêts")

    # -------------------------
    # 2️⃣ Démarrage véhicules
    # -------------------------
    vehicles = [
        VehicleAgent(f"vehicle{i}_p3@localhost", "vehicle123", PARKING_JID)
        for i in range(1, 11)
    ]

    for vehicle in vehicles:
        await vehicle.start(auto_register=False)
        await asyncio.sleep(0.5)  # éviter collision SPADE au démarrage

    print("[MAIN] ✅ Tous les véhicules démarrés")

    # -------------------------
    # 3️⃣ Laisser tourner indéfiniment
    # -------------------------
    while True:
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())
