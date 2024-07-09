
from src.decisions.HRL.DuelingLSTMCritic import DuelingLSTMCritic, DuelingLSTMCritic_top
from src.decisions.HRL.EpisodeBuffer import EpisodeBuffer
from src.decisions.HRL.EpisodeMemory import EpisodeMemory
from src.decisions.HRL.single_agent import SingleAgent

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



class HierarchicalRLModel:
    def __init__(self, hyp, state_dim,high_state_dim, action_dim,action_dim_high, n_agents):
        self.hyp = hyp
        self.batch_size = hyp.batch_size
        self.epsilon = hyp.eps_start
        self.critic_in, self.action_dim = state_dim + n_agents, action_dim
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

        self.t = 0

        # store the batched roles
        self.roles = torch.eye(n_agents).reshape(n_agents, 1, 1, n_agents).to(self.critic.device)
        self.batched_roles = self.roles.repeat(1, self.batch_size, hyp.lookup_step, 1).to(self.critic.device)

        #self.mixer = QMIXMixer_attention(self.n_agents, state_dim)
        self.high_dqn = DuelingLSTMCritic_top(high_state_dim, action_dim_high)

        self.optimiser = optim.Adam([
            {"params": self.critic.parameters()},
            {"params": self.high_dqn.parameters()}
        ], lr=hyp.learning_rate)

        self.new_episode()

    def get_agents(self):
        agents = []
        for i in self.ag_ixs:
            c = DuelingLSTMCritic(self.critic_in, self.action_dim)
            c.load_state_dict(self.critic.state_dict())
            agents.append(SingleAgent(c, self.roles[i]))
        return agents

    def act(self, obs, exploration=True):
        obs = torch.FloatTensor(obs).unsqueeze(1)
        o = torch.cat((self.roles[:, 0], obs), dim=-1)
        a, self.hcs = self.critic.sample_action(o, self.hcs, self.epsilon, exploration)
        return a

    def act_high(self, obs, exploration=True):
        obs = torch.FloatTensor(obs).unsqueeze(1)
        #o = torch.cat((self.roles[:, 0], obs), dim=-1)
        a, self.hcs = self.high_dqn.sample_high_action(obs, self.hcs, self.epsilon, exploration)
        return a
    
    def update(self, low_obs, high_obs, low_action, high_action, reward_total, n_low_obs, n_high_obs, done):
        self.t += 1
        done_mask = [float(not d) for d in done]

        # Pass single total reward
        self.episode_record.put([low_obs, high_obs, low_action, high_action, reward_total, n_low_obs, n_high_obs, done_mask])

        if len(self.episode_memory) >= self.hyp.min_epi_num and self.t % self.hyp.train_freq == 0:
            self.train()
            if self.t % self.hyp.target_update_period == 0:  # perform soft update
                for target_param, local_param in zip(self.critic_target.parameters(), self.critic.parameters()):
                    target_param.data.copy_(self.hyp.tau * local_param.data + (1.0 - self.hyp.tau) * target_param.data)

        self.episode_memory.put(self.episode_record)
        if all(done):
            self.new_episode()

    def new_episode(self):
        self.epsilon = max(self.hyp.eps_end, self.epsilon * self.hyp.eps_decay)
        self.episode_record = EpisodeBuffer()
        self.hcs = self.critic.init_hidden_state(self.n_agents, True)

    def train(self):
        (low_s,high_s, low_a_s, high_a_s, reward_total, n_low_s, n_high_s,dones) = self.episode_memory.sample(self.critic.device)
        A, B, T, I = low_s.size()

        n_ = torch.cat((self.batched_roles[:, :, :T], n_low_s), dim=-1).reshape(A * B, T, -1)
        with torch.no_grad():
            q_target = self.critic_target(n_, A * B).reshape(A, B, T, -1)

        q_target_max = q_target.max(-1)[0].view(A, B, T, -1).detach()
        targets = (reward_total) + self.hyp.gamma * q_target_max * dones

        o_ = torch.cat((self.batched_roles[:, :, :T], low_s), dim=-1)
        q_ = self.critic(o_.reshape(A * B, T, -1), A * B).reshape(A, B, T, -1).contiguous()
        q = q_.gather(-1, low_a_s)  ###.sum(0)

        critic_loss = F.smooth_l1_loss(q.sum(0), targets.sum(0))

        self.optimiser.zero_grad()
        critic_loss.backward()
        self.optimiser.step()

        # Code for DQN update
        self.dqn_update(high_s, high_a_s, reward_total, n_high_s, dones)

    def dqn_update(self, high_obs, high_actions, total_reward, next_obs, done_mask):
        # Compute Q-values using top layer DQN
        with torch.no_grad():
            next_q_values = self.high_dqn(next_obs)


        #prob here is 
        # q_values[0].shape
            #torch.Size([100, 16])
        # while
            #high_actions.view(-1, 1).shape 
            #torch.Size([1600, 1])

            
        # Flatten inputs
        #high_obs = high_obs.view(-1, high_obs.shape[-1])
        #high_actions = high_actions.view(-1, 1)
        #total_reward = total_reward.view(-1, 1)
        #done_mask = done_mask.view(-1, 1)

        # Compute Q-values for current states using top layer DQN
        q_values = self.high_dqn(high_obs)

        # Gather Q-values for actions taken #TODO: fix this high_actions reshaping
        q_values = q_values[0].gather(-1, high_actions)

        # Compute target Q-values
        target_q_values = total_reward + self.hyp.gamma * next_q_values[0].max(1)[0].view(-1, 1) * (1 - done_mask)

        # Compute DQN loss
        dqn_loss = F.smooth_l1_loss(q_values, target_q_values)

        # Optimize DQN
        self.optimiser.zero_grad()
        dqn_loss.backward()
        self.optimiser.step()
