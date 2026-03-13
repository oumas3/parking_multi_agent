from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message
import time

PRICE_PARK = 1  # dh / seconde

class SpotAgent(Agent):

    async def setup(self):
        self.vehicle = None
        self.start_time = None
        print(f"[{self.name}] 🔌 Spot prêt")
        self.add_behaviour(self.SpotBehaviour())

    class SpotBehaviour(CyclicBehaviour):

        async def run(self):
            msg = await self.receive(timeout=5)
            if not msg:
                return

            # =====================
            # 🚗 OCCUPATION
            # =====================
            if msg.metadata.get("type") == "OCCUPY":
                vehicle = msg.metadata.get("vehicle")
                if not vehicle:
                    return
                self.agent.vehicle = str(vehicle)
                self.agent.start_time = time.time()

                print(f"[{self.agent.name}] 🚗 Véhicule reçu : {self.agent.vehicle}")

                # Confirmer au parking (optionnel)
                confirm = Message(to="parking_manager_p1@localhost")
                confirm.set_metadata("type", "SPOT_OCCUPIED")
                confirm.set_metadata("vehicle", self.agent.vehicle)
                await self.send(confirm)

            # =====================
            # 🚪 LIBÉRATION
            # =====================
            elif msg.metadata.get("type") == "FREE":
                if not self.agent.vehicle or not self.agent.start_time:
                    return

                duration = int(time.time() - self.agent.start_time)
                cost = duration * PRICE_PARK
                print(f"[{self.agent.name}] 💰 Facture calculée = {cost} dh")

                # Envoyer facture au véhicule **via ExitAgent**
                bill = Message(to="exit_agent_p1@localhost")
                bill.set_metadata("type", "PAYMENT_REQUEST")
                bill.set_metadata("vehicle", self.agent.vehicle)
                bill.body = str(cost)
                await self.send(bill)

                # Confirmer au parking
                confirm = Message(to="parking_manager_p1@localhost")
                confirm.set_metadata("type", "SPOT_FREED")
                confirm.set_metadata("vehicle", self.agent.vehicle)
                await self.send(confirm)

                self.agent.vehicle = None
                self.agent.start_time = None
