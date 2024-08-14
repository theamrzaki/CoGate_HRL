import matplotlib.pyplot as plt
from typing import Dict, List, Tuple
from tqdm import tqdm
import collections, random, numpy as np, torch
from collections import Counter
import copy
import math,time
from itertools import product
import torch.nn.init as init

nn = torch.nn
F = torch.nn.functional
optim = torch.optim


class DuelingLSTMCritic(nn.Module):
  def __init__(self, state_dim, action_dim, h = 112):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

    # Add multi-head self-attention
    #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=4)

    #self.LSTM = nn.LSTM(h, h, batch_first=True)

    self.V = nn.Sequential(nn.Linear(h, h), nn.ReLU(),nn.Linear(h, 1))
    self.A = nn.Sequential(nn.Linear(h, h), nn.ReLU(),nn.Linear(h, action_dim))
    # Initialize parameters
    self.initialize_parameters()
    self.to(self.device)

  def initialize_parameters(self):
    # Custom initialization for linear layers
    for module in [self.Head, self.V, self.A]:
        for layer in module:
            if isinstance(layer, nn.Linear):
                init.xavier_normal_(layer.weight)
                init.zeros_(layer.bias)

  def forward(self, obs, hc=None):
    b = type(hc)==int
    #if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs)
    
    #x= x.permute(1, 0, 2)  # to change from [agent,seq,features] to [seq,agnet,features]
    #x, _ = self.attention(x, x, x)
    #x= x.permute(1, 0, 2) # to change from [seq,agnet,features] to [agent,seq,features] 

    #x, hc = self.LSTM(x, hc)
    v = self.V(x)
    a = self.A(x)
    # re-center (apx) advantage
    a = a - a.mean(dim=-1, keepdim=True)

    q = v + a
    return q if b else (q, hc) # dim = action dim (i.e. it computes Q(S, A) for all A)

  def sample_action(self, obs, hc, epsilon, exploration):
    ''' episilon greedy, for all agents, the agent dimension is 0 in obs '''
    output, hc = self(obs, hc)
    best = output.argmax(-1).detach().squeeze()
    if not exploration: return best.tolist(), hc
    A = obs.size(0)
    mask = (torch.rand(A) < epsilon).long()
    a_s = [random.randint(0,self.act_dim-1) if mask[i] else best[i].item() for i in range(A)]
    return a_s, hc

    # rndm = torch.randint(self.act_dim, (A, ))
    # ac = mask * rndm + (1-mask) * best
    # return ac.tolist(), hc

  #def init_hidden_state(self, batch_size=1, training=False):
  #  if training is True:
  #    return torch.zeros([1, batch_size, self.h_dim]).to(self.device), torch.zeros([1, batch_size, self.h_dim]).to(self.device)
  #  else:
  #    return torch.zeros([1, 1, self.h_dim]).to(self.device), torch.zeros([1, 1, self.h_dim]).to(self.device)
  def init_hidden_state(self, batch_size=1, training=False):
    return None  # No LSTM, so no hidden state needed

import torch
import torch.nn as nn
import torch.nn.init as init
import random

class DuelingLSTMCritic(nn.Module):
    def __init__(self, state_dim, action_dim, h=128):
        super().__init__()
        self.device = 'cpu'
        if torch.cuda.is_available(): 
            self.device = torch.cuda.current_device()

        self.h_dim = h
        self.act_dim = action_dim

        self.Head = nn.Sequential(nn.Linear(20 + 40, h), nn.ReLU())
        self.cpu_embedding = nn.Sequential(nn.Linear(4, 40), nn.ReLU())

        self.V = nn.Sequential(nn.Linear(h, 64), nn.ReLU(), nn.Linear(64, 1))
        self.A = nn.Sequential(nn.Linear(h, 64), nn.ReLU(), nn.Linear(64, action_dim))

        self.initialize_parameters()
        self.to(self.device)

    def initialize_parameters(self):
        for module in [self.Head, self.V, self.A]:
            for layer in module:
                if isinstance(layer, nn.Linear):
                    init.xavier_normal_(layer.weight)
                    init.zeros_(layer.bias)

    def forward(self, obs, hc=None):
        obs = obs.squeeze(1)
        try:
            cpu_util = self.cpu_embedding(obs[:, -4:])
            x = torch.cat((cpu_util, obs[:, :-4]), dim=-1)
        except Exception as e:
            a = 1
        x = self.Head(x)
        v = self.V(x)
        a = self.A(x)
        a = a - a.mean(dim=-1, keepdim=True)
        q = v + a
        return q if isinstance(hc, int) else (q, hc)

    def sample_action(self, obs, hc, epsilon, exploration):
        output, hc = self(obs, hc)
        best = output.argmax(-1).detach().squeeze()
        if not exploration: 
            return best.tolist(), hc
        A = obs.size(0)
        mask = (torch.rand(A) < epsilon).long()
        a_s = [random.randint(0, self.act_dim - 1) if mask[i] else best[i].item() for i in range(A)]
        return a_s, hc

    def init_hidden_state(self, batch_size=1, training=False):
        return None  # No LSTM, so no hidden state needed

class DuelingLSTMCritic_top(nn.Module):
  def __init__(self, state_dim, action_dim, h = 64):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

    #self.LSTM = nn.LSTM(h, h, batch_first=True)
    self.self_attention = nn.MultiheadAttention(embed_dim=h, num_heads=4, batch_first=True)

    self.V = nn.Sequential(nn.Linear(h, h), nn.ReLU(),nn.Linear(h, h), nn.ReLU(),nn.Linear(h, 1))
    self.A = nn.Sequential(nn.Linear(h, h), nn.ReLU(),nn.Linear(h, h), nn.ReLU(),nn.Linear(h, action_dim))
    # Initialize parameters
    self.initialize_parameters()
    self.to(self.device)

  def initialize_parameters(self):
    # Custom initialization for linear layers
    for module in [self.Head, self.V, self.A]:
        for layer in module:
            if isinstance(layer, nn.Linear):
                init.xavier_normal_(layer.weight)
                init.zeros_(layer.bias)

    # Initialize self-attention layer
    for module in [self.self_attention]:
        if isinstance(module, nn.MultiheadAttention):
            init.xavier_normal_(module.in_proj_weight)
            init.zeros_(module.in_proj_bias)
            init.xavier_normal_(module.out_proj.weight)
            init.zeros_(module.out_proj.bias)

  def forward(self, obs, hc=None):
    b = type(hc)==int
    #if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs)
    
    # Add a batch dimension for the self-attention layer
    # Transpose the input for the self-attention layer
    #try:
    #  attn_output, _ = self.self_attention(x, x, x)
    #  x = attn_output.transpose(0, 1)  # (batch_size, h_dim)
    #except Exception as e:
    #  at = 0
    #  pass

    #x, hc = self.LSTM(x, hc)
    v = self.V(x)
    a = self.A(x)
    # re-center (apx) advantage
    a = a - a.mean(dim=-1, keepdim=True)

    q = v + a
    return q if b else (q, hc) # dim = action dim (i.e. it computes Q(S, A) for all A)

  def sample_high_action(self, obs, hc, epsilon, exploration):
    '''Sample binary actions (0 or 1) based on output logits'''
    output, hc = self(obs, hc)
    logits = output.squeeze()
    if exploration and torch.rand(1).item() < epsilon:
        # Generate random binary actions
        actions = torch.randint(0, 2, logits.shape).float()
    else:
        # Choose the action with the highest logit value
        actions = (logits >= 0.5).float()
    # Ensure the output has size 16
    actions = actions.view(-1, self.act_dim)
    return actions.int().tolist()[0], hc

    # rndm = torch.randint(self.act_dim, (A, ))
    # ac = mask * rndm + (1-mask) * best
    # return ac.tolist(), hc

  #def init_hidden_state(self, batch_size=1, training=False):
  #  if training is True:
  #    return torch.zeros([1, batch_size, self.h_dim]).to(self.device), torch.zeros([1, batch_size, self.h_dim]).to(self.device)
  #  else:
  #    return torch.zeros([1, 1, self.h_dim]).to(self.device), torch.zeros([1, 1, self.h_dim]).to(self.device)
  def init_hidden_state(self, batch_size=1, training=False):
    return None  # No LSTM, so no hidden state needed


