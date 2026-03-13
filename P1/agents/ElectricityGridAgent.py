from spade.agent import Agent
from spade.behaviour import PeriodicBehaviour
from spade.message import Message


class ElectricityGridAgent(Agent):

    async def setup(self):
        print("[GRID] ⚡ Démarré")
        self.balance = 0.0  # kWh
        # Période = 50 secondes
        self.add_behaviour(self.GridBehaviour(period=600))

    class GridBehaviour(PeriodicBehaviour):

        async def run(self):
            msg = await self.receive(timeout=10)
            if not msg:
                return

            if msg.metadata.get("type") != "energy_decision":
                return

            try:
                decision, real, predicted = msg.body.split(",")

                real = float(real)
                predicted = float(predicted)

                if decision == "SELL_TO_GRID":
                    self.agent.balance += real
                    print(f"[GRID] 🟢 Achat énergie : {real:.2f} kW | Balance = {self.agent.balance:.2f}")

                elif decision == "BUY_FROM_GRID":
                    self.agent.balance -= predicted
                    print(f"[GRID] 🔴 Vente énergie : {predicted:.2f} kW | Balance = {self.agent.balance:.2f}")

                else:
                    print("[GRID] ⚖️ Aucun échange énergétique")

            except Exception as e:
                print("[GRID] ❌ Erreur message :", e)
