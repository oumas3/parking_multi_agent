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
CAPACITY_FILE = "data/parking_capacity_P1.json"
PARKING_JID = "parking_manager_p1@localhost"
def agent_password(jid: str) -> str:
    username = jid.split("@")[0]
    return os.environ[f"XMPP_{username.upper()}_PASSWORD"]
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

        print("[P1] Capacité réinitialisée (4 places)")
    else:
        print("[P1] Capacité déjà initialisée, pas de reset")

# =====================================================
# MAIN
# =====================================================
async def main():
    reset_parking_capacity()

    # Initialize infrastructure agents
    entry_gate = EntryGateAgent(
        "entry_gate_p1@localhost",
        agent_password("entry_gate_p1@localhost")
    )

    parking = ParkingManagerAgent(
        PARKING_JID,
        agent_password(PARKING_JID)
    )

    energy = EnergyManagerAgent(
        "energy_manager_p1@localhost",
        agent_password("energy_manager_p1@localhost")
    )

    solar = SolarAgent(
        "solar_p1@localhost",
        agent_password("solar_p1@localhost")
    )

    weather = WeatherAgent(
        "weather_p1@localhost",
        agent_password("weather_p1@localhost")
    )

    exit_agent = ExitAgent(
        "exit_agent_p1@localhost",
        agent_password("exit_agent_p1@localhost")
    )

    grid = ElectricityGridAgent(
        "grid_p1@localhost",
        agent_password("grid_p1@localhost")
    )

    # Initialize parking spot agents
    spots = [
        SpotAgent(
            f"spot{i}@localhost",
            agent_password(f"spot{i}@localhost")
        )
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

    # Start infrastructure agents
    for agent in infrastructure_agents:
        await agent.start(auto_register=False)

    print("[MAIN] Infrastructure started successfully.")

    # Initialize vehicle agents
    vehicles = [
        VehicleAgent(
            f"vehicle{i}_p1@localhost",
            agent_password(f"vehicle{i}_p1@localhost"),
            PARKING_JID
        )
        for i in range(1, 11)
    ]

    # Start vehicle agents
    for vehicle in vehicles:
        await vehicle.start(auto_register=False)
        await asyncio.sleep(0.5)

    print("[MAIN] All vehicle agents started.")

    # Keep the simulation running
    while True:
        await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
