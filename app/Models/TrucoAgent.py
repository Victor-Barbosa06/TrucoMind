import os
import torch
import torch.optim as optim
import random
from TrucoModel import TrucoModel

class TrucoAgent:

    def __init__(self, inputSize=18, outputSize=14, modelPath="models/model.pth"):

        self.model = TrucoModel(inputSize, outputSize)
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        self.lossFn = torch.nn.MSELoss()
        self.memory = []

        self.modelPath = modelPath
        os.makedirs(os.path.dirname(modelPath), exist_ok=True)

        if os.path.exists(modelPath):

            try:
                self.model.load_state_dict(torch.load(modelPath))
                print(f"Modelo carregado de {modelPath}")
            except:
                print("Falha ao carregar o modelo, iniciando do zero.")
        else:
            print("Nenhum modelo encontrado, iniciando do zero.")

    def chooseAction(self, stateVector, validActionsMask):

        with torch.no_grad():

            outputs = self.model(torch.tensor(stateVector, dtype=torch.float32))
            outputs = outputs - (1 - torch.tensor(validActionsMask, dtype=torch.float32)) * 1e6
            actionIdx = torch.argmax(outputs).item()

        return actionIdx

    def remember(self, stateVector, actionIdx, reward, nextStateVector, done):
        self.memory.append((stateVector, actionIdx, reward, nextStateVector, done))

    def learn(self, batchSize=32):

        if len(self.memory) < batchSize:
            return

        batch = random.sample(self.memory, batchSize)
        states, actions, rewards, nextStates, dones = zip(*batch)

        states = torch.tensor(states, dtype=torch.float32)
        actions = torch.tensor(actions, dtype=torch.int64)
        rewards = torch.tensor(rewards, dtype=torch.float32)
        nextStates = torch.tensor(nextStates, dtype=torch.float32)
        dones = torch.tensor(dones, dtype=torch.float32)

        qValues = self.model(states)
        qValues = qValues.gather(1, actions.unsqueeze(1)).squeeze(1)
        target = rewards + (1 - dones) * 0.99 * torch.max(self.model(nextStates), dim=1)[0]

        loss = self.lossFn(qValues, target)
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

    def saveModel(self):

        os.makedirs(os.path.dirname(self.modelPath), exist_ok=True)
        torch.save(self.model.state_dict(), self.modelPath)
        print(f"Modelo salvo em {self.modelPath}")