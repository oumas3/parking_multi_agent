from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message
import asyncio
import random

class VehicleAgent(Agent):

    def __init__(self, jid, password, entry_parking):
        super().__init__(jid, password)
        self.battery = random.randint(50, 100)
        self.current_parking = entry_parking
        self.spot_assigned = None
        self.state = "START"
        self.exit_agent = None
        self.time_parked = 0
        self.service_type = "PARK_ONLY"

    async def setup(self):
        print(f"[{self.name}] 🚗 Démarré (batterie={self.battery}%)")
        self.add_behaviour(self.ParkingProcess())

    class ParkingProcess(CyclicBehaviour):

        async def run(self):
            # 1️⃣ DEMANDE PARKING
            if self.agent.state == "START":
                # Déterminer le type de service
                self.agent.service_type = "PARK_AND_CHARGE" if self.agent.battery < 90 else "PARK_ONLY"
                msg = Message(to=self.agent.current_parking)
                msg.set_metadata("type", "PARK_REQUEST")
                msg.body = self.agent.service_type
                await self.send(msg)
                print(f"[{self.agent.name}] 🅿️ Demande à {self.agent.current_parking} ({self.agent.service_type})")
                self.agent.state = "WAITING"
                return

            msg = await self.receive(timeout=5)
            if not msg:
                return

            # 2️⃣ PLACE ATTRIBUÉE
            if msg.body.startswith("ACCEPT"):
                self.agent.spot_assigned = int(msg.body.split(":")[1])
                print(f"[{self.agent.name}] 🔁 Place attribuée : {self.agent.spot_assigned}")

                # Choix exit_agent selon parking
                if "p1" in self.agent.current_parking:
                    self.agent.exit_agent = "exit_agent_p1@localhost"
                elif "p2" in self.agent.current_parking:
                    self.agent.exit_agent = "exit_agent_p2@localhost"
                elif "p3" in self.agent.current_parking:
                    self.agent.exit_agent = "exit_agent_p3@localhost"

                self.agent.state = "PARKED"

                # Durée aléatoire de stationnement
                stay = random.randint(90, 150)
                self.agent.time_parked = stay
                print(f"[{self.agent.name}] ⏳ Stationné {stay}s")
                await asyncio.sleep(stay)

                # DEMANDE DE SORTIE
                exit_msg = Message(to=self.agent.exit_agent)
                exit_msg.set_metadata("type", "EXIT_REQUEST")
                exit_msg.set_metadata("vehicle", str(self.agent.jid))
                exit_msg.set_metadata("battery", str(self.agent.battery))            # converti en str
                exit_msg.set_metadata("time_parked", str(self.agent.time_parked))    # converti en str
                exit_msg.set_metadata("service_type", str(self.agent.service_type))  # converti en str
                await self.send(exit_msg)
                self.agent.state = "WAITING_BILL"

            # 3️⃣ PARKING PLEIN → ATTENTE
            elif msg.body == "WAIT":
                print(f"[{self.agent.name}] ⏳ Parking plein → attente")

            # 4️⃣ REDIRECTION PROPOSÉE
            elif msg.metadata.get("type") == "REDIRECT_PROPOSAL":
                target_parking = msg.body
                print(f"[{self.agent.name}] 🔄 Proposition : aller vers {target_parking}")

                # Décision aléatoire pour accepter/refuser
                decision = random.choice(["ACCEPT", "REFUSE"])
                print(f"[{self.agent.name}] 🤔 Décision = {decision}")

                reply = Message(to=str(msg.sender))
                reply.set_metadata("type", "REDIRECT_RESPONSE")
                reply.body = decision
                await self.send(reply)

                if decision == "ACCEPT":
                    # 🔹 Déplacement immédiat vers le nouveau parking
                    self.agent.current_parking = target_parking
                    self.agent.state = "START"
                    print(f"[{self.agent.name}] 🚦 Déplacement immédiat vers {self.agent.current_parking}")

                    # 🔹 Envoi immédiat de la demande au nouveau parking
                    msg_new = Message(to=self.agent.current_parking)
                    msg_new.set_metadata("type", "PARK_REQUEST")
                    msg_new.body = "PARK_AND_CHARGE" if self.agent.battery < 90 else "PARK_ONLY"
                    await self.send(msg_new)
                    print(f"[{self.agent.name}] 🅿️ Nouvelle demande à {self.agent.current_parking} ({msg_new.body})")

            # 5️⃣ REDIRECTION CONFIRMÉE
            elif msg.metadata.get("type") == "REDIRECT_TO":
                self.agent.current_parking = msg.body
                print(f"[{self.agent.name}] 🚦 Redirection vers {self.agent.current_parking}")
                self.agent.state = "START"

            # 6️⃣ FACTURE
            elif msg.metadata.get("type") == "INVOICE" and self.agent.state == "WAITING_BILL":
                print(f"[{self.agent.name}] 💳 Facture reçue : {msg.body}")
                self.agent.state = "EXIT_DONE"
                print(f"[{self.agent.name}] ✅ Sortie complète – FIN")
