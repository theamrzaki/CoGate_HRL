
from src.decisions.MultiAgent.DuelingLSTMCritic import DuelingLSTMCritic
from src.decisions.MultiAgent.EpisodeBuffer import EpisodeBuffer
from src.decisions.MultiAgent.EpisodeMemory import EpisodeMemory
from src.decisions.MultiAgent.single_agent import SingleAgent
from src.decisions.MultiAgent.Qmixer import QMIXMixer,QMIXMixer_attention,QMIXMixer_GNN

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


class CentralisedAgents:
  '''
  Vectorisation TODO:
  - update fn: q = critic(..)
  '''
  def __init__(self, hyp, state_dim, action_dim, n_agents):
    self.hyp = hyp
    self.batch_size = hyp.batch_size
    self.epsilon = hyp.eps_start
    self.critic_in, self.action_dim = state_dim+n_agents, action_dim
    self.episode_memory = EpisodeMemory(n_agents,
                                        batch_sample=hyp.batch_sample,
                                        max_epi_num=hyp.max_epi_num,
                                        max_epi_len=hyp.max_epi_len,
                                        batch_size=hyp.batch_size,
                                        lookup_step=hyp.lookup_step)
    self.ag_ixs = list(range(n_agents))
    self.n_agents = n_agents

    # Create Q functions
    self.critic = DuelingLSTMCritic(self.critic_in, action_dim)
    self.critic_target = DuelingLSTMCritic(self.critic_in, action_dim)
    self.critic_target.load_state_dict(self.critic.state_dict())

    self.optimiser = optim.Adam(self.critic.parameters(), lr=hyp.learning_rate)
    self.t = 0

    # store the batched roles
    self.roles = torch.eye(n_agents).reshape(n_agents, 1, 1, n_agents).to(self.critic.device)
    self.batched_roles = self.roles.repeat(1, self.batch_size, hyp.lookup_step, 1).to(self.critic.device)

    self.mixer = QMIXMixer(self.n_agents,state_dim)

    self.new_episode()

  def get_agents(self):
    agents = []
    for i in self.ag_ixs:
      c = DuelingLSTMCritic(self.critic_in, self.action_dim)
      c.load_state_dict(self.critic.state_dict())
      agents.append(SingleAgent(c, self.roles[i]))
    return agents

  def act(self, obs, exploration=True):
    obs = torch.FloatTensor(obs).unsqueeze(1).to(self.critic.device)
    o = torch.cat((self.roles[:,0], obs), dim=-1)
    a, self.hcs = self.critic.sample_action(o, self.hcs, self.epsilon, exploration)
    return a

  def update(self, obs, a, r, obs_prime, done):
    self.t += 1
    done_mask = [float(not d) for d in done]

    self.episode_record.put([obs, a, r, obs_prime, done_mask])

    if len(self.episode_memory) >= self.hyp.min_epi_num and self.t%self.hyp.train_freq==0:
      self.train()
      if self.t % self.hyp.target_update_period == 0:# perform soft update
        for target_param, local_param in zip(self.critic_target.parameters(), self.critic.parameters()):
          target_param.data.copy_(self.hyp.tau*local_param.data + (1.0-self.hyp.tau)*target_param.data)

    self.episode_memory.put(self.episode_record)
    if all(done):
      #self.episode_memory.put(self.episode_record)
      self.new_episode()

  def new_episode(self):
    self.epsilon = max(self.hyp.eps_end, self.epsilon * self.hyp.eps_decay) # Linear annealing
    print("********epsilon:",self.epsilon)
    self.episode_record = EpisodeBuffer()
    self.hcs = self.critic.init_hidden_state(self.n_agents, True)

  def train(self):
    print("$$-- training --$$")
    # Get batch from replay buffer
    (o_s, a_s, r_s, n_o_s, dones) = self.episode_memory.sample(self.critic.device)
    A,B,T,I = o_s.size()

    n_ = torch.cat((self.batched_roles[:,:,:T], n_o_s), dim=-1).reshape(A*B,T,-1)
    with torch.no_grad():
        q_target = self.critic_target(n_, A*B)[0].reshape(A, B, T, -1)

    q_target_max = q_target.max(-1)[0].view(A,B,T,-1).detach()
    targets = r_s + self.hyp.gamma * q_target_max * dones

    o_ = torch.cat((self.batched_roles[:,:,:T], o_s), dim=-1)
    q_ = self.critic(o_.reshape(A*B,T,-1), A*B).reshape(A, B, T, -1).contiguous()
    q = q_.gather(-1, a_s).sum(0)

   
    joint_q = self.mixer(o_s, q_.gather(-1, a_s))
    
    mix_loss = F.smooth_l1_loss(joint_q.sum(0), targets.sum(0))
    critic_loss = F.smooth_l1_loss(q.sum(0), targets.sum(0))
    total_loss = critic_loss + mix_loss

    self.optimiser.zero_grad()
    total_loss.backward()
    self.optimiser.step()

