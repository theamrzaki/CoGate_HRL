import matplotlib.pyplot as plt
from typing import Dict, List, Tuple
from tqdm import tqdm
import collections, random, numpy as np, torch
from collections import Counter
import copy
import math,time
from itertools import product

nn = torch.nn
F = torch.nn.functional
optim = torch.optim


class QMIXMixer_complicated(nn.Module):
    def __init__(self, num_agents, state_dim, hidden_dim=211):
        super(QMIXMixer_complicated, self).__init__()
        self.device = 'cpu'
        if torch.cuda.is_available():
            self.device = torch.cuda.current_device()
        self.state_dim = state_dim
        self.num_agents = num_agents
        self.hidden_dim = hidden_dim

        # Linear layer to project the global state to a joint hidden layer
        ##self.proj_layer = nn.Linear(state_dim, hidden_dim)
        self.proj_layer1 = nn.Linear(state_dim*num_agents, 100)
        self.proj_layer2 = nn.Linear(100, 50)
        ##self.proj_layer3 = nn.Linear(hidden_dim, hidden_dim)
        # Convolutional layers to project the global state to a joint hidden layer
        #self.conv1 = nn.Conv1d(state_dim, hidden_dim, kernel_size=3, stride=1, padding=1)
        #self.conv2 = nn.Conv1d(hidden_dim, hidden_dim, kernel_size=3, stride=1, padding=1)
        #self.conv3 = nn.Conv1d(hidden_dim, hidden_dim, kernel_size=3, stride=1, padding=1)

        #self.proj_layer = nn.Sequential(
        #    nn.Linear(state_dim, hidden_dim), nn.ReLU(),
        #    nn.Linear(hidden_dim, hidden_dim)
        #)
        # Hypernetworks to generate individual weights for each agent
        self.hyper_w = nn.ModuleList([
            nn.Sequential(
                nn.Linear(50, 20),
                nn.ReLU(),  # Add ReLU activation
                nn.Linear(20, 1)
            )
            for _ in range(num_agents)
        ])
        self.hyper_b = nn.ModuleList([
            nn.Sequential(
                nn.Linear(50, 20),
                nn.ReLU(),  # Add ReLU activation
                nn.Linear(20, 1)
            )
            for _ in range(num_agents)
        ])

    def forward(self, state, individual_qs):
          """
          Args:
              state (torch.Tensor): Global state tensor.
              individual_qs (list of torch.Tensor): List of individual Q-values for each agent.

          Returns:
              torch.Tensor: Joint Q-value.
          """
          self.to(individual_qs.device)
          
          # Project the global state to a joint hidden layer using convolutional layers
          x = F.relu(self.proj_layer1(state))
          x = F.relu(self.proj_layer2(x))
          ##x = F.relu(self.proj_layer3(x))
          print("After projection:", x.shape)

          # Global average pooling to reduce spatial dimensions
          ###x = F.adaptive_avg_pool2d(x, 1)
          ###x = x.view(x.size(0), -1)  # Flatten the spatial dimensions
          ###print("After pooling and flattening:", x.shape)

          # Generate weights for each agent using hypernetworks
          weights = [hyper(x) for hyper in self.hyper_w]
          biases = [hyper(x) for hyper in self.hyper_b]

          for w, b in zip(weights, biases):
              print("Weight shape:", w.shape, "Biases shape:", b.shape)
    
          # Combine individual Q-values with learned weights
          weighted_qs = [w * q + b for w, q, b in zip(weights, individual_qs, biases)]
          for w_q in weighted_qs:
              print("Weighted Q shape:", w_q.shape)
    
          # Sum up the weighted individual Q-values to get the joint Q-value
          joint_q = torch.sum(torch.stack(weighted_qs, dim=-1), dim=-1)
          print("Joint Q shape:", joint_q.shape)
          
          return joint_q
    

class QMIXMixer_simple(nn.Module):
    def __init__(self, num_agents, obs_dim, dropout_prob=0.5):
        super(QMIXMixer_simple, self).__init__()
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.mixing_layer = nn.Linear(obs_dim * num_agents, 1)
        self.dropout = nn.Dropout(p=dropout_prob)

    def forward(self, obs, individual_qs):
        self.to(individual_qs.device)
        weights = torch.abs(self.mixing_layer(obs))
        weights = F.softmax(weights, dim=1)
        weights = self.dropout(weights)  # Apply dropout
        # Expand dimensions to prepare for element-wise multiplication
        individual_qs_expanded = individual_qs.unsqueeze(-1)  # shape: (batch_size, num_agents, 1)
        mixing_weights_expanded = weights.unsqueeze(-2)  # shape: (batch_size, 1, num_agents)

        # Element-wise multiplication
        joint_q = torch.sum(individual_qs_expanded * mixing_weights_expanded, dim=-1)
        
        return joint_q
class QMIXMixer(nn.Module):
    def __init__(self, num_agents, state_dim, hidden_dim=211):
        super(QMIXMixer, self).__init__()
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.state_dim = state_dim
        self.num_agents = num_agents
        self.hidden_dim = hidden_dim

        self.proj_layer1 = nn.Linear(state_dim*num_agents, 100)
        self.proj_layer2 = nn.Linear(100, 50)

        # Use a single linear layer for mixing weights
        self.mixing_layer = nn.Linear(50, num_agents)

    def forward(self, state, individual_qs):
        self.to(individual_qs.device)
        x = F.relu(self.proj_layer1(state))
        x = F.relu(self.proj_layer2(x))

        mixing_weights = F.softmax(self.mixing_layer(x), dim=-1)

        # Expand dimensions to prepare for element-wise multiplication
        individual_qs_expanded = individual_qs.unsqueeze(-1)  # shape: (batch_size, num_agents, 1)
        mixing_weights_expanded = mixing_weights.unsqueeze(-2)  # shape: (batch_size, 1, num_agents)

        # Element-wise multiplication
        joint_q = torch.sum(individual_qs_expanded * mixing_weights_expanded, dim=-1)
        
        return joint_q
from torch_geometric.nn import GCNConv

class QMIXMixer_GNN(nn.Module):
    def __init__(self, num_agents, state_dim, hidden_dim=211):
        super(QMIXMixer_GNN, self).__init__()
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.state_dim = state_dim
        self.num_agents = num_agents
        self.hidden_dim = hidden_dim

        # Define the GCN layers
        self.gcn_layer1 = GCNConv(state_dim*num_agents, hidden_dim)
        self.gcn_layer2 = GCNConv(hidden_dim, 50)

        # Use a single linear layer for mixing weights
        self.mixing_layer = nn.Linear(50, num_agents)

    def forward(self, state, individual_qs):
        edge_index = torch.cartesian_prod(torch.arange(self.num_agents), torch.arange(self.num_agents)).t().contiguous()
        edge_index = edge_index.to(state.device)
        self.to(individual_qs.device)
        x = F.relu(self.gcn_layer1(state,edge_index))
        x = F.relu(self.gcn_layer2(x,edge_index))

        mixing_weights = F.softmax(self.mixing_layer(x), dim=-1)

        # Expand dimensions to prepare for element-wise multiplication
        individual_qs_expanded = individual_qs.unsqueeze(-1)  # shape: (batch_size, num_agents, 1)
        mixing_weights_expanded = mixing_weights.unsqueeze(-2)  # shape: (batch_size, 1, num_agents)

        # Element-wise multiplication
        joint_q = torch.sum(individual_qs_expanded * mixing_weights_expanded, dim=-1)
        
        return joint_q
class QMIXMixer_attention(nn.Module):
    def __init__(self, num_agents, state_dim, hidden_dim=211):
        super(QMIXMixer_attention, self).__init__()
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.state_dim = state_dim
        self.num_agents = num_agents
        self.hidden_dim = hidden_dim

        self.proj_layer1 = nn.Linear(state_dim*num_agents, 256)
        self.proj_layer2 = nn.Linear(256, 50)

        # Add multi-head self-attention
        self.attention = nn.MultiheadAttention(embed_dim=50, num_heads=5)

        # Use a single linear layer for mixing weights
        self.mixing_layer = nn.Linear(50, num_agents)

    def forward(self, state, individual_qs):
        self.to(individual_qs.device)
        x = F.relu(self.proj_layer1(state))
        x = F.relu(self.proj_layer2(x))

        # Apply self-attention
        x, _ = self.attention(x, x, x)

        mixing_weights = F.softmax(self.mixing_layer(x), dim=-1)

        # Expand dimensions to prepare for element-wise multiplication
        individual_qs_expanded = individual_qs.unsqueeze(-1)  # shape: (batch_size, num_agents, 1)
        mixing_weights_expanded = mixing_weights.unsqueeze(-2)  # shape: (batch_size, 1, num_agents)

        # Element-wise multiplication
        joint_q = torch.sum(individual_qs_expanded * mixing_weights_expanded, dim=-1)
        
        return joint_q