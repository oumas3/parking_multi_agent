from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message

class EntryGateAgent(Agent):
    class HandleEntry(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=10)
            if not msg:
                return

            print(f"[ENTRY GATE] Message reçu : {msg.body}")

            if msg.body == "REQUEST_PARKING":
                forward = Message(
                    to="parking_manager_p3@localhost",
                    body="PARK_AND_CHARGE"  # toujours PARK_AND_CHARGE pour tester
                )
                await self.send(forward)

            else:
                reply = Message(
                    to=str(msg.sender),
                    body=msg.body
                )
                await self.send(reply)
                print(f"[ENTRY GATE] Réponse envoyée : {msg.body}")

    async def setup(self):
        print("[ENTRY GATE] Démarré")
        self.add_behaviour(self.HandleEntry())
