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


# Configuration
NODE = "P2"
CAPACITY_FILE = f"data/parking_capacity_{NODE}.json"
PARKING_JID = f"parking_manager_{NODE.lower()}@localhost"


def agent_password(jid: str) -> str:
    """Retrieve the agent password from environment variables."""
    username = jid.split("@")[0]
    return os.environ[f"XMPP_{username.upper()}_PASSWORD"]


def agent_jid(name: str) -> str:
    """Generate the XMPP identifier for the current node."""
    return f"{name}_{NODE.lower()}@localhost"


def reset_parking_capacity():
    """Initialize parking capacity if no state file exists."""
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

        print(f"[{NODE}] Parking capacity initialized.")
    else:
        print(f"[{NODE}] Existing parking capacity preserved.")


async def main():
    reset_parking_capacity()

    # Initialize infrastructure agents
    entry_gate = EntryGateAgent(
        agent_jid("entry_gate"),
        agent_password(agent_jid("entry_gate"))
    )

    parking = ParkingManagerAgent(
        PARKING_JID,
        agent_password(PARKING_JID)
    )

    energy = EnergyManagerAgent(
        agent_jid("energy_manager"),
        agent_password(agent_jid("energy_manager"))
    )

    solar = SolarAgent(
        agent_jid("solar"),
        agent_password(agent_jid("solar"))
    )

    weather = WeatherAgent(
        agent_jid("weather"),
        agent_password(agent_jid("weather"))
    )

    exit_agent = ExitAgent(
        agent_jid("exit_agent"),
        agent_password(agent_jid("exit_agent"))
    )

    grid = ElectricityGridAgent(
        agent_jid("grid"),
        agent_password(agent_jid("grid"))
    )

    # Initialize parking spot agents
    spots = [
        SpotAgent(
            agent_jid(f"spot{i}"),
            agent_password(agent_jid(f"spot{i}"))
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

    print(f"[{NODE}] Infrastructure started successfully.")

    # Initialize vehicle agents
    vehicles = [
        VehicleAgent(
            agent_jid(f"vehicle{i}"),
            agent_password(agent_jid(f"vehicle{i}")),
            PARKING_JID
        )
        for i in range(1, 11)
    ]

    # Start vehicle agents
    for vehicle in vehicles:
        await vehicle.start(auto_register=False)
        await asyncio.sleep(0.5)

    print(f"[{NODE}] All vehicle agents started.")

    # Keep the simulation running
    while True:
        await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
