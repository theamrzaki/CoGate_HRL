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
class EpisodeMemory():
  def __init__(self, n_agents, batch_sample=False, max_epi_num=100, max_epi_len=500,
                      batch_size=1, lookup_step=None):
    self.n_agents = n_agents
    self.max_epi_num = max_epi_num
    self.max_epi_len = max_epi_len
    self.batch_size = batch_size
    self.lookup_step = lookup_step
    self.memory = collections.deque(maxlen=self.max_epi_num)
    self.sample = self.batch_sample if batch_sample else self.sequential_sample

  def put(self, episode):
    ##print("@@@@ appedning to memory:",len(self.memory))
    self.memory.append(episode)

  #def convert(self, sample, T, device):
  #  # sample:  [B, (o,a,r,n,d), T, A, values] >>> (o,a,r,n,d) [A,B,T,I]

  #  # I think I have to perform this triple loop unfortunately
  #  D = [[[ep[i][:,j] for ep in sample] for j in range(self.n_agents)] for i in range(5)]
  #  o, a, r, n, d = D

  #  cv = lambda ten,dty: torch.tensor(ten, dtype=dty).reshape(self.n_agents,len(sample),T,-1).to(device)
  #  o, r, n, d = map(lambda x:cv(x, torch.float), [o, r, n, d])
  #  a = cv(a, torch.long)

  #  return o, a, r, n, d

  def convert(self, sample, T, device):
    # sample: [B, (low_obs, high_obs, low_action, high_action, reward_total, n_low_obs, n_high_obs, done_mask), T, A, values]

    # I think I have to perform this triple loop unfortunately
    B = len(sample)
    #problem is here
    # for the low_obs -> it works with multiple agents so it can be ep[i][:,j]
    # while for the high_obs -> it works with a single agent so it should be ep[i]
    # but this code does not differentiate between the two
    # can you help me with that? I am not sure how to fix it
    #D = [[[ep[i][:,j] if isinstance(ep[i], list) else ep[i] for ep in sample] for j in range(self.n_agents)] for i in range(8)]
    
    D = []
    for i in range(8):
        inner_list_1 = []
        for j in range(self.n_agents):
            if i in [1,3,6]:#index for high_obs, high_action, n_high_obs 
              inner_list_2 = []
              for ep in sample:
                 inner_list_2.append(ep[i][0])
              inner_list_1.append(inner_list_2)
              break #only add the first element as it is the same for all agents
            else:
              inner_list_2 = []
              for ep in sample:
                inner_list_2.append(ep[i][:,j])
              inner_list_1.append(inner_list_2)
        D.append(inner_list_1)
    low_obs, high_obs, low_action, high_action, reward_total, n_low_obs, n_high_obs, done_mask = D

    cv = lambda ten, dty: torch.tensor(ten, dtype=dty).reshape(self.n_agents, B, T, -1).to(device)
    low_obs, n_low_obs = map(lambda x: cv(x, torch.float), [low_obs, n_low_obs])
    low_action, reward_total = map(lambda x: cv(x, torch.long), [low_action, reward_total])
    done_mask = cv(done_mask, torch.float)
    
    cv_1 = lambda ten, dty: torch.tensor(ten, dtype=dty).reshape(1, B, T, -1).to(device)
    high_obs, n_high_obs = map(lambda x: cv_1(x, torch.float), [high_obs, n_high_obs])
    high_action = torch.tensor(high_action,dtype=torch.long).reshape(1, B, T, -1).to(device)
    

    return low_obs, high_obs, low_action, high_action, reward_total, n_low_obs, n_high_obs, done_mask

  def sequential_sample(self, device):
    # Benefit: Whole episode update. Downside: batch-size = 1
    idx = np.random.randint(0, len(self.memory))
    episode = self.memory[idx].sample()
    return self.convert([episode], len(episode), device)

  def batch_sample(self, device):
    # Cuts off episode lengths to the minimum length / look-ahead step
    ##print(len(self.memory))
    sampled_episodes = random.sample(self.memory, self.batch_size)

    T_min = min(map(len, sampled_episodes))
    min_step = min(self.max_epi_len, T_min)
    #print(min_step)
    T = self.lookup_step if min_step > self.lookup_step else min_step

    sample_buffer = []
    for episode in sampled_episodes:
      idx = np.random.randint(0, len(episode)-T+1)# random subset of episode
      sample = episode.sample(lookup_step=T, idx=idx)
      sample_buffer.append(sample)
    #print(len(sample_buffer),T)
    return self.convert(sample_buffer, T, device)

  def __len__(self):
    return len(self.memory)
import torch.nn.init as init
