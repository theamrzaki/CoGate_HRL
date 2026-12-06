# CoGate: Hierarchical Learning and Auction-Based Cooperation for Vehicular Edge Computing

**CoGate** is a cooperative task-offloading framework for Vehicular Edge Computing (VEC) that coordinates autonomous vehicles (AVs) and parked vehicles to support cooperative perception (CP). It combines hierarchical reinforcement learning (HRL) with a reverse-auction mechanism to coordinate task allocation, form cooperative worker groups, and incentivize resource contribution.

**Repository:** [https://github.com/theamrzaki/CoGate_HRL](https://github.com/theamrzaki/CoGate_HRL)
 
---

## Overview

Cooperative perception enables AVs to improve traffic situational awareness by sharing and aggregating perception results. However, perception tasks can require computational resources beyond what an individual vehicle can provide. Parked vehicles offer an additional source of edge computing capacity, but their participation cannot be assumed: vehicles must be incentivized to contribute their resources.

CoGate addresses this challenge through two coordinated decisions:

1. **Task offloading:** Assign perception tasks to available vehicles according to their computational capabilities and task requirements.
2. **Worker cooperation and incentives:** Organize parked vehicles into cooperative groups and use a reverse auction to encourage participation in perception aggregation.

The objective is to improve perception quality while accounting for resource availability, execution constraints, and the economic cost of cooperation.

## CoGate Architecture

CoGate employs a two-level hierarchical reinforcement learning architecture.

### Lower level: Decentralized task offloading

The lower-level controller uses **QMIX** to coordinate task-offloading decisions. It learns decentralized policies for assigning tasks to available vehicles while leveraging centralized training.

### Upper level: Cooperative group formation

The upper-level controller uses a **Deep Q-Network (DQN)** to determine cooperative worker-group configurations. The state and action representations are designed to reduce the complexity of the group-formation decision process.

### Auction-based incentive mechanism

CoGate incorporates a reverse auction to incentivize parked vehicles to contribute computational resources. Vehicles participate by submitting bids, allowing the coordination mechanism to account for the economic cost of forming cooperative groups.

The incentive mechanism is intended to support economically sustainable cooperation while considering properties such as individual rationality and truthful bidding.

## Key Features

- **Hierarchical decision-making:** Separates task offloading from cooperative worker-group formation.
- **Multi-agent reinforcement learning:** Uses QMIX for decentralized task-allocation policies.
- **Group-level coordination:** Uses DQN to manage cooperative worker configurations.
- **Auction-based incentives:** Integrates reverse-auction decisions into cooperative resource management.
- **Joint performance and cost evaluation:** Considers traffic awareness, cooperation costs, and resource allocation.
- **Vehicular edge computing:** Investigates the use of parked vehicles as additional computational resources for cooperative perception.

## Reported Results

In the evaluated scenarios, CoGate achieves:

| Evaluation metric | Reported improvement |
|---|---:|
| Traffic awareness compared with non-cooperative schemes | **16% improvement** |
| Cooperation cost compared with cooperative schemes without auctions | **28% reduction** |

These results highlight the potential of combining hierarchical learning and auction-based incentives to improve both the operational effectiveness and economic feasibility of cooperative perception.

*The reported improvements are specific to the evaluated experimental configurations and comparison baselines.*

## Repository Structure

The repository contains the implementation, simulation components, supporting modules, and experiment-related resources.

```text
CoGate_HRL/
├── assets/                         # Supporting assets
├── entities/                       # Simulation entities
├── marllib/                        # Multi-agent RL components
├── saved_sims/                     # Saved simulation resources
├── scripts/exp-peer                # Experiment and execution scripts fo CoGate
├── sims/                            # Simulation components
├── src/                             # Source modules
├── static_deployment.py             # Static deployment experiments
├── static_deployment_createDataset.py
├── qcpto.py                         # Q-CPTO implementation
└── reqs.txt                         # Python dependencies
```

## Getting Started

### 1. Clone the Repository

Clone the CoGate repository and navigate to the project directory:

```bash
git clone https://github.com/theamrzaki/CoGate_HRL.git
cd CoGate_HRL
```

### 2. Set Up the Python Environment

Create a virtual environment:

```bash
python -m venv cogate-env
```

Activate the environment.

**Linux / macOS:**

```bash
source cogate-env/bin/activate
```

**Windows (PowerShell):**

```powershell
cogate-env\Scripts\Activate.ps1
```

### 3. Install Dependencies

Install the Python packages listed in the requirements file:

```bash
pip install -r reqs.txt
```

### 4. Train the Hierarchical Reinforcement Learning Model

To train the CoGate hierarchical reinforcement learning (HRL) model, execute:

```bash
python src/decisions/HRL/Delay_Perception_Quality_utility_HRL.py
```

This script runs the HRL training procedure, including the lower-level task-offloading and upper-level cooperative group-formation decisions.

### 5. Run the Experiments

CoGate includes experiment scripts for evaluating its performance under different system configurations.

#### CPU Variation Experiments

To evaluate CoGate under different computational resource configurations, run the following scripts:

```bash
python scripts/exp-peer/cpu/auto_1.py
python scripts/exp-peer/cpu/auto_2.py
python scripts/exp-peer/cpu/auto_3.py
python scripts/exp-peer/cpu/auto_4.py
python scripts/exp-peer/cpu/auto_5.py
```

#### User Variation Experiments

To evaluate CoGate under different numbers of task-generating users, run:

```bash
python scripts/exp-peer/users/auto_1.py
python scripts/exp-peer/users/auto_2.py
python scripts/exp-peer/users/auto_3.py
python scripts/exp-peer/users/auto_4.py
python scripts/exp-peer/users/auto_5.py
```

Each experiment script executes a specific configuration within its corresponding experiment group. Together, these experiments support the evaluation of CoGate under varying computational capacities and task demands.

**Note:** The dependency list may not cover every component required by the reinforcement-learning and simulation modules. In particular, the compatible PyTorch and MARLlib/RLlib environment should be configured according to the versions used in the experiments. The exact training and evaluation commands should be taken from the corresponding experiment scripts.

## Reproducibility

The repository provides implementation and simulation resources for investigating CoGate's hierarchical task allocation and cooperative group formation.

For reproducible evaluation, the following information should accompany a specific experiment:

- Python and dependency versions.
- Reinforcement-learning framework and configuration.
- Simulation parameters and vehicle configurations.
- Training episodes, evaluation episodes, and random seeds.
- Auction and worker-compensation parameters.
- Baseline configurations and evaluation metrics.

The reported results should be interpreted in the context of the corresponding simulation configuration.

## Research Context

CoGate investigates the intersection of:

- Vehicular Edge Computing (VEC).
- Cooperative Perception (CP).
- Task Offloading and Resource Allocation.
- Multi-Agent Reinforcement Learning (MARL).
- Hierarchical Reinforcement Learning (HRL).
- Reverse Auctions and Economic Incentive Mechanisms.
