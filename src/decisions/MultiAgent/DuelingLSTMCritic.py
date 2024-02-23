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

"""
class DuelingLSTMCritic(nn.Module):
  def __init__(self, state_dim, action_dim, h = 100):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

    # Add multi-head self-attention
    #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=5)

    self.LSTM = nn.LSTM(h, h, batch_first=True)

    self.V = nn.Sequential(nn.Linear(h, h), nn.ReLU(),nn.Linear(h, h), nn.ReLU(), nn.Linear(h, 1))
    self.A = nn.Sequential(nn.Linear(h, h), nn.ReLU(),nn.Linear(h, h), nn.ReLU(), nn.Linear(h, action_dim))
    self.to(self.device)

  def forward(self, obs, hc):
    b = type(hc)==int
    if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs.to(self.device))

    #x= x.permute(1, 0, 2)  # to change from [agent,seq,features] to [seq,agnet,features]
    #x, _ = self.attention(x, x, x)
    #x= x.permute(1, 0, 2) # to change from [seq,agnet,features] to [agent,seq,features]

    x, hc = self.LSTM(x, hc)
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

  def init_hidden_state(self, batch_size=1, training=False):
    if training is True:
      return torch.zeros([1, batch_size, self.h_dim]).to(self.device), torch.zeros([1, batch_size, self.h_dim]).to(self.device)
    else:
      return torch.zeros([1, 1, self.h_dim]).to(self.device), torch.zeros([1, 1, self.h_dim]).to(self.device)
"""

class DuelingLSTMCritic(nn.Module):
    def __init__(self, state_dim, action_dim, h=64):
        super().__init__()
        self.device = 'cpu'
        if torch.cuda.is_available(): 
            self.device = torch.cuda.current_device()

        self.h_dim = h
        self.act_dim = action_dim

        self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

        # Add multi-head self-attention
        #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=5)

        #self.LSTM = nn.LSTM(h, h, batch_first=True)

        self.V = nn.Sequential(nn.Linear(h, h), nn.ReLU(), nn.Linear(h, 1))
        self.A = nn.Sequential(nn.Linear(h, h), nn.ReLU(), nn.Linear(h, action_dim))
        self.to(self.device)

    def forward(self, obs, hc):
        b = type(hc) == int
        #if b: hc = self.init_hidden_state(hc, True)

        # Treat input as a single sequence
        x = self.Head(obs.to(self.device))
    
        #x = x.permute(1, 0, 2)  # to change from [agent,seq,features] to [seq,agnet,features]
        #x, _ = self.attention(x, x, x)
        #x = x.permute(1, 0, 2) # to change from [seq,agnet,features] to [agent,seq,features] 

        #x, hc = self.LSTM(x, hc)
        v = self.V(x)
        a = self.A(x)
        # re-center (apx) advantage
        a = a - a.mean(dim=-1, keepdim=True)

        q = v + a
        return q if b else (q, hc)  # dim = action dim (i.e. it computes Q(S, A) for all A)

    def sample_action(self, obs, hc, epsilon, exploration):
        ''' episilon greedy, for all agents, the agent dimension is 0 in obs '''
        output, hc = self(obs, hc)
        best = output.argmax(-1).detach().squeeze()
        if not exploration: return best.tolist(), hc
        A = obs.size(0)
        mask = (torch.rand(A) < epsilon).long()
        a_s = [random.randint(0, self.act_dim - 1) if mask[i] else best[i].item() for i in range(A)]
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