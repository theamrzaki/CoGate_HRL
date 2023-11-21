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

  def convert(self, sample, T, device):
    # sample:  [B, (o,a,r,n,d), T, A, values] >>> (o,a,r,n,d) [A,B,T,I]

    # I think I have to perform this triple loop unfortunately
    D = [[[ep[i][:,j] for ep in sample] for j in range(self.n_agents)] for i in range(5)]
    o, a, r, n, d = D

    cv = lambda ten,dty: torch.tensor(ten, dtype=dty).reshape(self.n_agents,len(sample),T,-1).to(device)
    o, r, n, d = map(lambda x:cv(x, torch.float), [o, r, n, d])
    a = cv(a, torch.long)

    return o, a, r, n, d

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

