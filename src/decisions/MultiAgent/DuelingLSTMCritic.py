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
class DuelingLSTMCritic_a__(nn.Module):
    def __init__(self, state_dim, action_dim, h=256):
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
        # Initialize parameters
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
    
class DuelingLSTMCritic_single(nn.Module):
  def __init__(self, state_dim, action_dim, h = 112):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()
    self.num_agents_global = 10
    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

    # Add multi-head self-attention
    #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=5)

    ##self.LSTM = nn.LSTM(h, h, batch_first=True)
    ##self.V = nn.Sequential(nn.Linear(h, h), nn.ReLU(),nn.Linear(h, h), nn.ReLU(), nn.Linear(h, 1))
    ###self.A = nn.Sequential(nn.Linear(h, h), nn.ReLU(),nn.Linear(h, h), nn.ReLU(), nn.Linear(h, 10))

    #self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())
    self.V = nn.Sequential(nn.Linear(h, h), nn.ReLU(),nn.Linear(h, h), nn.ReLU(),nn.Linear(h, 1))
    self.A = nn.Sequential(nn.Linear(h, h), nn.ReLU(),nn.Linear(h, h), nn.ReLU(),nn.Linear(h, self.num_agents_global))

    #output_dim = 10#num_agents
    #self.linear_output =nn.Sequential( nn.Linear(h, h),nn.Linear(h, output_dim))

    self.to(self.device)

    


  def forward(self, obs, hc):
    b = type(hc)==int
    if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs.to(self.device))
    #x= x.permute(1, 0, 2)  # to change from [agent,seq,features] to [seq,agnet,features]
    #x, _ = self.attention(x, x, x)
    #x= x.permute(1, 0, 2) # to change from [seq,agnet,features] to [agent,seq,features] 

    #x = self.Head(x)
    v = self.V(x)
    a = self.A(x)
    # re-center (apx) advantage
    a = a - a.mean(dim=-1, keepdim=True)

    q = v + a
    #q_mapped = self.linear_output(q)  # Apply linear layer for output mapping
    #q_mapped_clamped =  #torch.clamp(q_mapped, 0, 4)  # Clamp the values to [0, 4]
    q_mapped_discrete = torch.round(torch.sigmoid(q) * 4)#torch.round(q_mapped_clamped)  # Round to the nearest integer
    
    return q_mapped_discrete if b else (q_mapped_discrete, hc)

  def sample_action(self, obs, hc, epsilon, exploration):
    ''' episilon greedy, for all agents, the agent dimension is 0 in obs '''
    output, hc = self(obs, hc)
    best = output.detach().squeeze()
    #--> if fine grained exploration
    #if not exploration: return best.long().tolist(), hc
    #A = 10 #obs.size(0)
    #mask = (torch.rand(A) < epsilon).long()
    #a_s = [random.randint(0,self.act_dim-1) if mask[i] else best[i].long().item() for i in range(A)]
    #return a_s, hc
    #--> if all exploration
    if exploration and random.random() < epsilon:
        # Explore: With probability epsilon, take a random action
        random_action = [random.randint(0, self.act_dim - 1) for i in range(self.num_agents_global)]
        return random_action, hc
    else:
        # Exploit: Take the action with Q-values directly
        return best.long().tolist(), hc
    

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


class DuelingLSTMCritic_2paths(nn.Module):
    def __init__(self, state_dim, action_dim, h=64):
        super().__init__()
        self.device = 'cpu'
        if torch.cuda.is_available():
            self.device = torch.cuda.current_device()
            
        self.cpu_dim = 4
        remaining_dim = state_dim - 20 - 1 - self.cpu_dim  # --> 28-20-4 = 14
        self.budget_dim = 20 + 1
        self.awareness_dim = 20 + remaining_dim
        self.awareness_dim_embedding = 64
        self.action_dim = action_dim
        self.lstm_hidden_size = 32
        self.act_dim = action_dim

        # LSTM network for processing budget observations
        self.gru = nn.GRU(self.budget_dim, self.lstm_hidden_size, batch_first=True)

        # Additional awarness layer
        self.awarness_layer = nn.Sequential(
            nn.Linear(self.awareness_dim, 112),
            nn.ReLU(),
            nn.Linear(112, self.awareness_dim_embedding)
        )

        # Additional head layer
        self.head = nn.Sequential(
            nn.Linear(20+self.lstm_hidden_size + self.awareness_dim_embedding+ self.cpu_dim, 112),
            nn.ReLU()
        )


        # Linear layers for value and advantage streams
        self.V = nn.Sequential(
            nn.Linear(112, 64),
            nn.ReLU(),
            nn.Linear(64, 1)
        )

        self.A = nn.Sequential(
            nn.Linear(112, 64),
            nn.ReLU(),
            nn.Linear(64, action_dim)
        )

        self.to(self.device)

    def forward(self, obs, hc):
        b = type(hc) == int
        obs = obs.to(self.device)

        budget_obs = torch.cat((obs[:, :, :20], obs[:, :, -1:]), dim=-1)
        awareness_obs = torch.cat((obs[:, :, :20], obs[:, :, 20:-5]), dim=-1)
        cpu_obs = torch.cat((obs[:, :, :20], obs[:, :, -5:-1]), dim=-1)

        # Pass budget_obs through the LSTM
        lstm_out, hc = self.gru(budget_obs)

        # Pass cpu_obs through the MLP
        awareness_out = self.awarness_layer(awareness_obs)

        # Concatenate LSTM output with awareness_obs
        concatenated_obs = torch.cat((lstm_out, awareness_out,cpu_obs), dim=-1)

        # Pass through the head layers
        head_out = self.head(concatenated_obs)

        # Pass through value and advantage streams
        v = self.V(head_out)
        a = self.A(head_out)

        # Re-center (approximately) the advantage
        a = a - a.mean(dim=-1, keepdim=True)

        # Compute Q-value
        q = v + a

        return q if b else (q, hc)  # dim = action dim (i.e. it computes Q(S, A) for all A)

    def sample_action(self, obs, hc, epsilon, exploration):
        ''' epsilon greedy, for all agents, the agent dimension is 0 in obs '''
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



class DuelingLSTMCritic_20users(nn.Module):
  def __init__(self, state_dim, action_dim, h = 256):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU(),nn.Linear(h, 128), nn.ReLU())

    # Add multi-head self-attention
    #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=4)

    #self.LSTM = nn.LSTM(h, h, batch_first=True)

    self.V = nn.Sequential(nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, 32), nn.ReLU(),nn.Linear(32, 1))
    self.A = nn.Sequential(nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, 32), nn.ReLU(),nn.Linear(32, action_dim))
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

  def forward(self, obs, hc):
    b = type(hc)==int
    #if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs.to(self.device))
    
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

class DuelingLSTMCritic_verygood(nn.Module):
  def __init__(self, state_dim, action_dim, h = 256):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

    # Add multi-head self-attention
    #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=4)

    #self.LSTM = nn.LSTM(h, h, batch_first=True)
    # LSTM layer to process sequential input
    lstm_hidden_dim=128
    self.lstm = nn.LSTM(input_size=state_dim, hidden_size=lstm_hidden_dim, batch_first=True)

    self.V = nn.Sequential(nn.Linear(h, 128), nn.ReLU(),nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, 1))
    self.A = nn.Sequential(nn.Linear(h, 128), nn.ReLU(),nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, action_dim))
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

  def forward(self, obs, hc):
    b = type(hc)==int
    #if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs.to(self.device))
    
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



class DuelingLSTMCritic(nn.Module):
  def __init__(self, state_dim, action_dim, h = 256):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

    # Add multi-head self-attention
    #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=4)

    #self.LSTM = nn.LSTM(h, h, batch_first=True)
    # LSTM layer to process sequential input
    lstm_hidden_dim=128
    #self.GRU = nn.GRU(input_size=h, hidden_size=256, batch_first=True)

    self.V = nn.Sequential(nn.Linear(h, 128), nn.ReLU(),nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, 1))
    self.A = nn.Sequential(nn.Linear(h, 128), nn.ReLU(),nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, action_dim))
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

  def forward(self, obs, hc):
    b = type(hc)==int
    #if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs.to(self.device))
    
    #x= x.permute(1, 0, 2)  # to change from [agent,seq,features] to [seq,agnet,features]
    #x, _ = self.attention(x, x, x)
    #x= x.permute(1, 0, 2) # to change from [seq,agnet,features] to [agent,seq,features] 

    #x, hc = self.GRU(x)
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


class DuelingLSTMCriticaaa(nn.Module):
  def __init__(self, state_dim, action_dim, h = 256):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU(),nn.Linear(h, 128))

    # Add multi-head self-attention
    #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=4)

    #self.LSTM = nn.LSTM(h, h, batch_first=True)
    # LSTM layer to process sequential input
    lstm_hidden_dim=128
    #self.GRU = nn.GRU(input_size=h, hidden_size=256, batch_first=True)

    self.V = nn.Sequential(nn.Linear(128, 128), nn.ReLU(),nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, 1))
    self.A = nn.Sequential(nn.Linear(128, 128), nn.ReLU(),nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, action_dim))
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

  def forward(self, obs, hc):
    b = type(hc)==int
    #if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs.to(self.device))
    
    #x= x.permute(1, 0, 2)  # to change from [agent,seq,features] to [seq,agnet,features]
    #x, _ = self.attention(x, x, x)
    #x= x.permute(1, 0, 2) # to change from [seq,agnet,features] to [agent,seq,features] 

    #x, hc = self.GRU(x)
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


class DuelingLSTMCritic_(nn.Module):
  def __init__(self, state_dim, action_dim, h = 256):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

    # Add multi-head self-attention
    #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=4)

    #self.LSTM = nn.LSTM(h, h, batch_first=True)
    # LSTM layer to process sequential input
    lstm_hidden_dim=128
    #self.GRU = nn.GRU(input_size=h, hidden_size=256, batch_first=True)

    self.V = nn.Sequential(nn.Linear(h, 128),nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, 1))
    self.A = nn.Sequential(nn.Linear(h, 128),nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, action_dim))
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

  def forward(self, obs, hc):
    b = type(hc)==int
    #if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs.to(self.device))
    
    #x= x.permute(1, 0, 2)  # to change from [agent,seq,features] to [seq,agnet,features]
    #x, _ = self.attention(x, x, x)
    #x= x.permute(1, 0, 2) # to change from [seq,agnet,features] to [agent,seq,features] 

    #x, hc = self.GRU(x)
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

class DuelingLSTMCritic_lstmmm(nn.Module):
    def __init__(self, state_dim, action_dim, h=256, fc_hidden_dim=64):
        super(DuelingLSTMCritic, self).__init__()
        self.device = 'cpu'
        if torch.cuda.is_available():
            self.device = torch.cuda.current_device()

        self.state_dim = state_dim
        self.action_dim = action_dim
        self.lstm_hidden_dim = h
        self.fc_hidden_dim = fc_hidden_dim

        # LSTM layer to process sequential input
        self.lstm = nn.LSTM(input_size=state_dim, hidden_size=h, batch_first=True)

        self.V = nn.Sequential(nn.Linear(h, 128), nn.ReLU(),nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, 1))
        self.A = nn.Sequential(nn.Linear(h, 128), nn.ReLU(),nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, action_dim))

        self.to(self.device)

    def forward(self, obs, hc=None):
        b = type(hc)==int
        # Assume obs is of shape (batch_size, sequence_length, state_dim)
        batch_size, sequence_length, _ = obs.size()

        # Flatten the sequence for LSTM input
        obs_flat = obs.view(batch_size * sequence_length, -1)

        # LSTM forward pass
        lstm_out, _ = self.lstm(obs_flat.view(batch_size, sequence_length, -1))

        # Extract the last output of the LSTM sequence
        lstm_last_output = lstm_out[:, -1, :]  # (batch_size, lstm_hidden_dim)

        # Value stream (V)
        v = self.V(lstm_last_output)

        # Advantage stream (A)
        a = self.A(lstm_last_output)

        # Reshape advantage to match the batch_size x action_dim
        a = a.view(batch_size, self.action_dim)

        # Calculate Q-values
        q = v + (a - a.mean(dim=1, keepdim=True))

        return q if b else (q, hc)
    
    def sample_action(self, obs, hc, epsilon, exploration):
        """Epsilon-greedy action selection based on the current policy."""
        output, hc = self(obs.to(self.device), hc)  # Move obs to self.device

        if not exploration:
            # Greedy action selection (exploitation)
            best_actions = output.argmax(dim=-1).detach().squeeze()
            return best_actions.tolist(), hc
        else:
            # Epsilon-greedy action selection (exploration)
            A = obs.size(0)
            mask = (torch.rand(A) < epsilon).to(torch.bool).to(self.device)  # Move mask to self.device
            best_actions = output.argmax(dim=-1).detach().squeeze()
            random_actions = torch.randint(0, self.action_dim, (A,)).to(self.device)  # Move random_actions to self.device
            selected_actions = torch.where(mask, random_actions, best_actions)

        return selected_actions.tolist(), hc

    def init_hidden_state(self, batch_size=1, training=False):
        return None  # No LSTM state initialization needed for this simple architecture
 


class DuelingLSTMCritic__(nn.Module):
  def __init__(self, state_dim, action_dim, h = 256):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

    # Add multi-head self-attention
    #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=4)

    #self.LSTM = nn.LSTM(h, h, batch_first=True)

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

  def forward(self, obs, hc):
    b = type(hc)==int
    #if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs.to(self.device))
    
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



class DuelingLSTMCritic_256_128(nn.Module):
  def __init__(self, state_dim, action_dim, h = 256):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

    # Add multi-head self-attention
    #self.attention = nn.MultiheadAttention(embed_dim=h, num_heads=4)

    #self.LSTM = nn.LSTM(h, h, batch_first=True)

    self.V = nn.Sequential(nn.Linear(h, 128), nn.ReLU(),nn.Linear(128, 1))
    self.A = nn.Sequential(nn.Linear(h, 128), nn.ReLU(),nn.Linear(128, action_dim))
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

  def forward(self, obs, hc):
    b = type(hc)==int
    #if b: hc = self.init_hidden_state(hc, True)

    # Treat input as a single sequence
    x = self.Head(obs.to(self.device))
    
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



class DuelingLSTMCritic__(nn.Module):
    def __init__(self, state_dim, action_dim, h=64):
        super().__init__()
        self.device = 'cpu'
        if torch.cuda.is_available():
            self.device = torch.cuda.current_device()

        remaining_dim = state_dim - 10 - 1  # --> 28-10-4 = 14
        self.budget_dim = 10 + 1
        self.awareness_dim = 10 + remaining_dim
        self.action_dim = action_dim
        self.lstm_hidden_size = 32
        self.act_dim = action_dim

        # LSTM network for processing budget observations
        self.gru = nn.GRU(self.budget_dim, self.lstm_hidden_size, batch_first=True)

        # Additional head layer
        self.head = nn.Sequential(
            nn.Linear(self.lstm_hidden_size + self.awareness_dim, 112),
            nn.ReLU()
        )

        # Linear layers for value and advantage streams
        self.V = nn.Sequential(
            nn.Linear(112, 64),
            nn.ReLU(),
            nn.Linear(64, 1)
        )

        self.A = nn.Sequential(
            nn.Linear(112, 64),
            nn.ReLU(),
            nn.Linear(64, action_dim)
        )

        self.to(self.device)

    def forward(self, obs, hc):
        b = type(hc) == int
        obs = obs.to(self.device)

        budget_obs = torch.cat((obs[:, :, :10], obs[:, :, -1:]), dim=-1)
        awareness_obs = torch.cat((obs[:, :, :10], obs[:, :, 10:-1]), dim=-1)

        # Pass budget_obs through the LSTM
        lstm_out, hc = self.gru(budget_obs)

        # Concatenate LSTM output with awareness_obs
        concatenated_obs = torch.cat((lstm_out, awareness_obs), dim=-1)

        # Pass through the head layers
        head_out = self.head(concatenated_obs)

        # Pass through value and advantage streams
        v = self.V(head_out)
        a = self.A(head_out)

        # Re-center (approximately) the advantage
        a = a - a.mean(dim=-1, keepdim=True)

        # Compute Q-value
        q = v + a

        return q if b else (q, hc)  # dim = action dim (i.e. it computes Q(S, A) for all A)

    def sample_action(self, obs, hc, epsilon, exploration):
        ''' epsilon greedy, for all agents, the agent dimension is 0 in obs '''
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



class DuelingLSTMCritic____(nn.Module):
    def __init__(self, state_dim, action_dim, h=64):
        super().__init__()
        self.device = 'cpu'
        if torch.cuda.is_available():
            self.device = torch.cuda.current_device()

        remaining_dim = state_dim - 10 - 1  # --> 28-10-4 = 14
        self.budget_dim = 10 + 1
        self.awareness_dim = 10 + remaining_dim
        self.action_dim = action_dim
        self.act_dim = action_dim

        # Layer for processing awareness information
        self.awareness_layer = nn.Sequential(
            nn.Linear(self.awareness_dim, 64),
            nn.ReLU()
        )

        # Additional head layer
        self.head = nn.Sequential(
            nn.Linear(64 + self.budget_dim, 112),
            nn.ReLU()
        )

        # Linear layers for value and advantage streams
        self.V = nn.Sequential(
            nn.Linear(112, 64),
            nn.ReLU(),
            nn.Linear(64, 1)
        )

        self.A = nn.Sequential(
            nn.Linear(112, 64),
            nn.ReLU(),
            nn.Linear(64, action_dim)
        )

        self.to(self.device)

    def forward(self, obs, hc):
        b = type(hc) == int
        obs = obs.to(self.device)

        budget_obs = torch.cat((obs[:, :, :10], obs[:, :, -1:]), dim=-1)
        awareness_obs = torch.cat((obs[:, :, :10], obs[:, :, 10:-1]), dim=-1)

        # Pass awareness observations through the awareness layer
        awareness_out = self.awareness_layer(awareness_obs)

        # Concatenate budget and processed awareness observations
        concatenated_obs = torch.cat((awareness_out, budget_obs), dim=-1)

        # Pass through the head layers
        head_out = self.head(concatenated_obs)

        # Pass through value and advantage streams
        v = self.V(head_out)
        a = self.A(head_out)

        # Re-center (approximately) the advantage
        a = a - a.mean(dim=-1, keepdim=True)

        # Compute Q-value
        q = v + a

        return q if b else (q, hc)  # dim = action dim (i.e. it computes Q(S, A) for all A)

    def sample_action(self, obs, hc, epsilon, exploration):
        ''' epsilon greedy, for all agents, the agent dimension is 0 in obs '''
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

