# Parking_multi_DEV — Multi-Agent Solar-Powered Smart Parking System

> A distributed multi-agent system for intelligent parking management with solar energy optimization, federated machine learning, and real-time coordination across multiple parking facilities.

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Agents](#agents)
- [Machine Learning](#machine-learning)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Docker Deployment](#docker-deployment)
- [Data](#data)

---

## Overview

`parking_multi_DEV` is a multi-facility smart parking system that integrates:

- **Multi-agent coordination** across 3 independent parking facilities (P1, P2, P3)
- **Solar energy management** with real-time prediction and grid integration
- **Federated machine learning** — each parking node trains locally and contributes to a shared global model without sharing raw data
- **Weather-aware decision making** for energy and occupancy forecasting
- **Automated entry/exit gate control** with vehicle tracking

---

## Architecture

```
parking_multi_DEV/
│
├── P1/   ← Parking Facility 1 (independent node)
├── P2/   ← Parking Facility 2 (independent node)
└── P3/   ← Parking Facility 3 (independent node)
```

Each facility (P1, P2, P3) is a **fully self-contained node** with its own agent stack, ML models, data, and Docker configuration. Nodes collaborate via a **Federated Server Agent** that aggregates locally trained models without centralizing raw data.

---

## Project Structure

```
Px/
├── agents/
│   ├── coordinator_agent.py        # Orchestrates all agents within the facility
│   ├── entry_gate_agent.py         # Manages vehicle entry and spot assignment
│   ├── exit_agent.py               # Manages vehicle exit and billing
│   ├── spot_agent.py               # Monitors individual parking spot status
│   ├── vehicle_agent.py            # Tracks vehicle state and metadata
│   ├── parking_manager_agent.py    # High-level capacity and policy management
│   ├── energy_manager_agent.py     # Coordinates energy usage and storage
│   ├── solar_agent.py              # Monitors and forecasts solar panel output
│   ├── weather_agent.py            # Fetches and models weather conditions
│   ├── ElectricityGridAgent.py     # Interfaces with the external electricity grid
│   └── federated_server_agent.py   # Federated learning coordination
│
├── ml/
│   ├── train_parking_model.py      # Trains occupancy prediction model
│   ├── train_solar_ml.py           # Trains solar output prediction model
│   └── models/
│       ├── parking_ml_model.pkl
│       ├── energy_encoder.pkl
│       └── action_encoder.pkl
│
├── data/
│   ├── parking_capacity.json       # Spot layout and capacity config
│   ├── parking_capacity_Px.json    # Facility-specific capacity
│   ├── energy_dataset.csv          # Historical energy data
│   ├── parking_ml_dataset.csv      # Historical occupancy data
│   └── parking_usage.csv           # Usage logs
│
├── main.py                         # Entry point for the facility node
├── train_energy_model.py           # Energy regression model training
├── energy_regressor.pkl            # Trained energy regressor
├── docker-compose.yml              # Container orchestration
├── requirements.txt                # Python dependencies
└── prosody.cfg.lua                 # XMPP messaging config (agent communication)
```

---

## Agents

| Agent | Role |
|---|---|
| `coordinator_agent` | Central hub — starts, stops, and routes messages between agents |
| `entry_gate_agent` | Validates and admits vehicles, assigns spots |
| `exit_agent` | Processes departures and computes session data |
| `spot_agent` | Real-time monitoring of each individual parking spot |
| `vehicle_agent` | Maintains vehicle identity and session state |
| `parking_manager_agent` | Enforces capacity rules and availability policies |
| `energy_manager_agent` | Balances solar, battery, and grid energy sources |
| `solar_agent` | Reads solar panel output and predicts near-future generation |
| `weather_agent` | Supplies weather data to inform energy and demand forecasts |
| `ElectricityGridAgent` | Buys/sells power with the grid based on energy surplus/deficit |
| `federated_server_agent` | Aggregates ML model updates from all facilities |

---

## Machine Learning

### Models per Facility

| Model | File | Purpose |
|---|---|---|
| Parking occupancy | `ml/parking_ml_model.pkl` | Predicts available spots |
| Solar output | `ml/solar_model.pkl` | Forecasts solar energy generation |
| Energy regression | `energy_regressor.pkl` | Models energy consumption |
| Weather | `ml/weather_model.pkl` | Local weather feature model |

### Federated Learning

Each facility trains its models **locally** on its own data. The `federated_server_agent` collects model weights from all nodes and performs **federated aggregation** — producing a global model that benefits from all facilities' data without any raw data leaving the node.

### Training

```bash
# Train the energy regression model
python train_energy_model.py

# Train the parking occupancy model
python ml/train_parking_model.py

# Train the solar prediction model
python ml/train_solar_ml.py
```

---

## Getting Started

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- An XMPP server (Prosody, configured via `prosody.cfg.lua`)

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/parking_multi_DEV.git
cd parking_multi_DEV

# Install dependencies for a facility (e.g., P1)
cd P1
pip install -r requirements.txt
```

### Run a Facility Node

```bash
cd P1
python main.py
```

Repeat for P2 and P3 in separate terminals (or use Docker).

---

## Configuration

Each facility has its own `parking_capacity_Px.json` defining:

- Total number of spots
- Spot types (standard, EV charging, reserved, etc.)
- Solar panel capacity
- Grid connection parameters

Edit this file before launching to match your physical setup.

---

## Docker Deployment

Each facility ships with its own `docker-compose.yml` for containerized deployment.

```bash
# Start facility P1
cd P1
docker-compose up --build

# Start all 3 facilities (from project root)
docker-compose -f P1/docker-compose.yml up -d
docker-compose -f P2/docker-compose.yml up -d
docker-compose -f P3/docker-compose.yml up -d
```

---

## Data

| File | Description |
|---|---|
| `data/energy_dataset.csv` | Historical energy consumption and solar generation logs |
| `data/parking_ml_dataset.csv` | Timestamped occupancy records used for ML training |
| `data/parking_usage.csv` | Raw vehicle entry/exit event log |
| `data/parking_capacity.json` | Global capacity configuration |
| `data/parking_capacity_Px.json` | Facility-specific capacity override |

---

## Tech Stack

- **Python 3.11** — Core runtime
- **SPADE / XMPP** — Agent communication framework (via Prosody)
- **scikit-learn** — Machine learning models
- **Docker** — Containerized deployment
- **Federated Aggregation** — Privacy-preserving distributed learning

---

> Built as part of the **AGENT_SOLAR** research initiative — intelligent energy-aware multi-agent systems for sustainable urban infrastructure.
