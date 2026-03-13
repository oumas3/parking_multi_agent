from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message

class ExitAgent(Agent):

    async def setup(self):
        print("[EXIT AGENT] 🚪 Démarré")
        self.add_behaviour(self.HandleExit())

    class HandleExit(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=5)
            if not msg:
                return

            if msg.metadata.get("type") == "EXIT_REQUEST":
                vehicle_jid = str(msg.metadata.get("vehicle"))
                battery = msg.metadata.get("battery")
                time_parked = msg.metadata.get("time_parked")
                service_type = msg.metadata.get("service_type")

                print(f"[EXIT AGENT] 🚪 {vehicle_jid} demande sortie | Batterie={battery}% | Temps={time_parked}s | Service={service_type}")

                forward = Message(to="parking_manager_p2@localhost")
                forward.set_metadata("type", "EXIT_REQUEST")
                forward.set_metadata("vehicle", vehicle_jid)
                forward.set_metadata("battery", battery)
                forward.set_metadata("time_parked", time_parked)
                forward.set_metadata("service_type", service_type)
                await self.send(forward)
