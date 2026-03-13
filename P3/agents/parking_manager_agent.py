from spade.agent import Agent
from spade.behaviour import CyclicBehaviour
from spade.message import Message
import json
import random

CAPACITY_FILE = "data/parking_capacity_P3.json"
OTHER_PARKINGS = [
    "parking_manager_p2@localhost",
    "parking_manager_p3@localhost"
]

class ParkingManagerAgent(Agent):

    async def setup(self):
        print("[P3 PARKING MANAGER] 🅿️ Démarré")

        # ================= PARKING =================
        self.pending_redirect = {}

        try:
            with open(CAPACITY_FILE, "r") as f:
                self.capacity = json.load(f)
            print("[P3] Capacité déjà initialisée, pas de reset")
        except FileNotFoundError:
            self.capacity = {
                "capacity": 4,
                "vehicles_inside": {},
                "free_spots": [1, 2, 3, 4],
                "queue": []
            }

        # ================= ENERGY =================
        self.energy_kw = 0  # sera mis à jour par INITIAL_ENERGY
        self.real_energy_kw = 0
        self.balance_dh = 0
        self.energy_request_sent = False

        # ================= BEHAVIOURS =================
        self.add_behaviour(self.ReceiveInitialEnergy())       # Réception énergie prédite
        self.add_behaviour(self.HandleVehicleRequests())      # Entrée véhicules
        self.add_behaviour(self.ReceiveExitRequest())         # Sortie véhicules + facture
        self.add_behaviour(self.InterParkingBehaviour())      # Communication inter-parkings
        self.add_behaviour(self.EnergyBehaviour())            # Gestion énergie interne

    # ================= RECEIVE INITIAL ENERGY =================
    class ReceiveInitialEnergy(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=1)
            if not msg or msg.metadata.get("type") != "INITIAL_ENERGY":
                return

            self.agent.energy_kw = float(msg.body)
            self.agent.real_energy_kw = random.uniform(80, 800)
            print(f"[P3] ⚡ Énergie prédite (ML) = {self.agent.energy_kw:.2f} kW | Énergie réelle = {self.agent.real_energy_kw:.2f} kW")
            self.kill()

    # ================= VEHICLE ENTRY =================
    class HandleVehicleRequests(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=1)
            if not msg or msg.metadata.get("type") != "PARK_REQUEST":
                return

            vehicle = str(msg.sender)

            if vehicle in self.agent.capacity["vehicles_inside"]:
                return

            # 🚧 Parking plein
            if not self.agent.capacity["free_spots"]:
                if vehicle not in self.agent.capacity["queue"]:
                    self.agent.capacity["queue"].append(vehicle)
                print("[P3] 🚧 Parking plein → interrogation des autres parkings")
                for p in OTHER_PARKINGS:
                    ask = Message(to=p)
                    ask.set_metadata("type", "CHECK_AVAILABILITY")
                    ask.set_metadata("from", "P2")
                    await self.send(ask)

                reply = Message(to=vehicle)
                reply.body = "WAIT"
                await self.send(reply)
                return

            # ✅ Place libre
            spot = self.agent.capacity["free_spots"].pop(0)
            self.agent.capacity["vehicles_inside"][vehicle] = spot

            reply = Message(to=vehicle)
            reply.body = f"ACCEPT:{spot}"
            await self.send(reply)

            print(f"[P3] 🚗 {vehicle} → place {spot}")

    # ================= VEHICLE EXIT + FACTURE =================
    class ReceiveExitRequest(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=1)
            if not msg or msg.metadata.get("type") != "EXIT_REQUEST":
                return

            vehicle = msg.metadata.get("vehicle")
            battery = float(msg.metadata.get("battery", 0))
            time_parked = float(msg.metadata.get("time_parked", 0))
            service_type = msg.metadata.get("service_type", "PARK_ONLY")

            if vehicle not in self.agent.capacity["vehicles_inside"]:
                return

            # Libération de la place
            spot = self.agent.capacity["vehicles_inside"].pop(vehicle)
            self.agent.capacity["free_spots"].append(spot)
            print(f"[P3] 🚪 {vehicle} sort | Place {spot} libérée")

            # 💰 CALCUL FACTURE
            if service_type == "PARK_ONLY":
                price = time_parked * 0.05
            elif service_type == "PARK_AND_CHARGE":
                price = (100 - battery) * 2.5
                self.agent.real_energy_kw -= (100 - battery)
            else:
                price = 0

            self.agent.balance_dh += price

            # Envoi facture
            invoice = Message(to=vehicle)
            invoice.set_metadata("type", "INVOICE")
            invoice.body = f"Montant à payer: {price:.2f} DH | Énergie restante={self.agent.real_energy_kw:.2f} kW"
            await self.send(invoice)

            print(f"[P3] 💰 Facture envoyée à {vehicle} = {price:.2f} DH | Énergie restante = {self.agent.real_energy_kw:.2f} kW")

            # ➡️ Servir la file
            if self.agent.capacity["queue"]:
                next_vehicle = self.agent.capacity["queue"].pop(0)
                self.agent.capacity["vehicles_inside"][next_vehicle] = spot

                msg_accept = Message(to=next_vehicle)
                msg_accept.body = f"ACCEPT:{spot}"
                await self.send(msg_accept)
                print(f"[P3] ➡️ {next_vehicle} prend la place {spot}")

    # ================= INTER PARKING =================
    class InterParkingBehaviour(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=1)
            if not msg:
                return

            t = msg.metadata.get("type")
            if t == "CHECK_AVAILABILITY":
                reply = Message(to=str(msg.sender))
                reply.set_metadata("type", "PARKING_AVAILABLE" if self.agent.capacity["free_spots"] else "NO_PARKING_AVAILABLE")
                reply.set_metadata("from", "P3")
                await self.send(reply)

            elif t == "PARKING_AVAILABLE":
                if not self.agent.capacity["queue"]:
                    return

                vehicle = self.agent.capacity["queue"][0]
                target = msg.metadata.get("from")

                if vehicle in self.agent.pending_redirect:
                    return

                self.agent.pending_redirect[vehicle] = target

                proposal = Message(to=vehicle)
                proposal.set_metadata("type", "REDIRECT_PROPOSAL")
                proposal.body = target
                await self.send(proposal)

            elif t == "REDIRECT_RESPONSE":
                vehicle = str(msg.sender)
                if vehicle not in self.agent.pending_redirect:
                    return

                if msg.body == "ACCEPT":
                    target = self.agent.pending_redirect[vehicle]
                    if vehicle in self.agent.capacity["queue"]:
                        self.agent.capacity["queue"].remove(vehicle)

                    redirect = Message(to=vehicle)
                    redirect.set_metadata("type", "REDIRECT_TO")
                    redirect.body = target
                    await self.send(redirect)
                    print(f"[P3] 🔁 {vehicle} redirigé vers {target}")
                else:
                    print(f"[P3] ⏳ {vehicle} refuse → reste en attente")

                del self.agent.pending_redirect[vehicle]

    # ================= ENERGY MANAGEMENT =================
    class EnergyBehaviour(CyclicBehaviour):
        async def run(self):
            if self.agent.energy_kw <= 100 and not self.agent.energy_request_sent:
                self.agent.energy_request_sent = True
                print("[P3] ⚡ Énergie faible → demande envoyée")
                for p in OTHER_PARKINGS:
                    req = Message(to=p)
                    req.set_metadata("type", "ENERGY_REQUEST")
                    req.body = "NEED_100"
                    await self.send(req)

            msg = await self.receive(timeout=1)
            if not msg:
                return

            t = msg.metadata.get("type")
            if t == "ENERGY_TRANSFERRED":
                self.agent.energy_kw += 100
                self.agent.balance_dh -= 100
                self.agent.energy_request_sent = False
                print(f"[P3] ⚡ +100kW | Énergie={self.agent.energy_kw} | Solde={self.agent.balance_dh} DH")
            elif t == "ENERGY_NOT_AVAILABLE":
                print("[P3] ⚠️ Aucune offre d’énergie reçue (continuer fonctionnement)")
