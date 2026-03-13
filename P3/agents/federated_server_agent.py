from spade.agent import Agent
import asyncio 

class FederatedServerAgent(Agent):
    async def setup(self):
        print("[FEDERATED] Serveur prêt (agrégation à venir)")
