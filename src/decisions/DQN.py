import os
import numpy as np
from sklearn.preprocessing import normalize

from assets.helpers import sorters
from assets import delays
from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod,SystemModel

from src.decisions import Delay_Perception_heuristic,Delay_Perception_multi_tier_heuristic
from src.migration import run_migration_if_needed,run_migration_if_needed_no_offloading,log_adjacent_workers,log_redundancy_with_perception_intensity,log_redundancy_with_perception_intensity_multi_tier
from src.sender import users_send_data,users_send_data_no_offloading,workers_send_data,workers_send_data_no_offloading


#region state and reward
def get_state(users,workers):
    #----------pi_onetier_avg----pi_multitier_avg--------------#
    pi_onetier_list = []
    pi_multitier_list = []
    for u in users:
        w = workers[u.worker_associated]
        workers_2nd_list = sum([len(ww.vehicle_list) for ww in w.worker_second_offloading_list])
        pi_onetier_list.append(len(w.vehicle_list))
        pi_multitier_list.append(workers_2nd_list+ len(w.vehicle_list))

    pi_onetier_avg   = sorters.get_avg(pi_onetier_list)
    pi_multitier_avg = sorters.get_avg(pi_multitier_list)

    #----------adjacent_workers------------------#
    adjacent_worker_list = []
    for u in users:
        adjacent_worker_list.append(u.adjacent_workers_perception_intensity[-1])
    adjacent_workers_avg = sorters.get_avg(adjacent_worker_list)

    return (pi_onetier_avg,pi_multitier_avg,adjacent_workers_avg)


def get_state_image(users,workers):
    #for normalization --> https://stackoverflow.com/a/44257532
    image = []
    for u in users:
        if u.worker_associated != -1:
            w = workers[u.worker_associated]
        if u.worker_associated_no_offloading != -1:
            w = workers[u.worker_associated_no_offloading]
        if u.worker_associated != -1 or u.worker_associated_no_offloading != -1:
            workers_2nd_list = sum([len(ww.vehicle_list) for ww in w.worker_second_offloading_list])
            pi_onetier = len(w.vehicle_list)
            pi_multitier = workers_2nd_list+ len(w.vehicle_list)
            adjacent_workers = u.adjacent_workers_perception_intensity[-1]
            dist_worker_associated_to_ego = delays.dist_between_2_devices(u,w)
            dist_avg_2nd_worker_list_associated_to_ego = [delays.dist_between_2_devices(u,ww) for ww in w.worker_second_offloading_list]
            dist_avg_2nd_worker_list_associated_to_ego = sorters.get_avg(dist_avg_2nd_worker_list_associated_to_ego)
            w_cpu = w.cpuFreq
        else:
            pi_onetier = 0
            pi_multitier = 0
            adjacent_workers = 0
            dist_worker_associated_to_ego = 0
            dist_avg_2nd_worker_list_associated_to_ego = 0
            w_cpu = 0        
        image.append((w_cpu,pi_onetier,pi_multitier,adjacent_workers,dist_worker_associated_to_ego,dist_avg_2nd_worker_list_associated_to_ego))
    image = np.array(image)
    image = normalize(image, axis=0, norm='max')  
    image = torch.Tensor(image)
    image = torch.reshape(image, (1,1,len(users), 6))
    return image

def get_reward(users):
    avg_delay_list = []
    for u in users:
        if len(u._delays) >0:
            avg_delay_list.append(u._delays[-1])
        else:
            avg_delay_list.append(0)
    delay_list_avg = sorters.get_avg(avg_delay_list)

    new_sensed_cars_list = []
    for u in users:
        if len(u.new_sensed_cars_list) >0:
            new_sensed_cars_list.append(u.new_sensed_cars_list[-1])
        else:
            new_sensed_cars_list.append(0)
    new_sensed_cars_list_avg = sorters.get_avg(new_sensed_cars_list)

    reward = new_sensed_cars_list_avg - 0.05*delay_list_avg
    return new_sensed_cars_list_avg,delay_list_avg, reward
#endregion




def env_step(action,sim):
    if action[0][0].item() == 0:#no-offloading
        #selected_workers = {}
        #for u in sim.users:
        #    selected_workers[u] = -1
        selected_workers = Delay_Perception_heuristic.solve(sim.users,sim.workers,sim.first_offlading,sim)

        sim.log.add_no_offloading()

        #run migration if needed
        run_migration_if_needed_no_offloading(sim.users,sim.workers,selected_workers,sim.log)

        #to identify the 2nd offloading list
        workers_send_data_no_offloading(sim.users,sim.workers,selected_workers,sim)

        #vehicle sends new batch of data (emiiter and reciever)
        users_send_data_no_offloading(sim.users,sim.workers,sim.log)

        log_redundancy_with_perception_intensity(sim.users,sim.workers,sim,no_offloading=True)
    if action[0][0].item() == 1:#one-tier
        selected_workers = Delay_Perception_heuristic.solve(sim.users,sim.workers,sim.first_offlading,sim)
        sim.log.add_one_tier()

        #run migration if needed
        run_migration_if_needed(sim.users,sim.workers,selected_workers,sim.log)
        sim.first_offlading = True #to just run first offloading (for case of no migration)

        #to identify the 2nd offloading list
        workers_send_data(sim.users,sim.workers,selected_workers,sim)

        #vehicle sends new batch of data (emiiter and reciever)
        users_send_data(sim.users,sim.workers,sim.log,sim)

        log_adjacent_workers(sim.users,sim.workers,sim)
        log_redundancy_with_perception_intensity(sim.users,sim.workers,sim)
        
    elif action[0][0].item() == 2:#multi-tier
        selected_workers = Delay_Perception_multi_tier_heuristic.solve_first_offloading(sim.users,sim.workers,sim.first_offlading,sim)
        sim.log.add_multi_tier()

        run_migration_if_needed(sim.users,sim.workers,selected_workers,sim.log)
        sim.first_offlading = True #to just run first offloading (for case of no migration)

        #------------second offloading----------------#
        workers_send_data(sim.users,sim.workers,selected_workers,sim)

        #TODO needs to be called here
        #users_send_data_third_step(sim.users,sim.workers,sim.log)
        users_send_data(sim.users,sim.workers,sim.log,sim,hybrid_action_multi=True)
        
        log_adjacent_workers(sim.users,sim.workers,sim)
        log_redundancy_with_perception_intensity_multi_tier(sim.users,sim.workers,sim)

    reward = get_reward(sim.users)
    return reward





import math

#region DQN network
def select_action(state,sim):
    global steps_done
    sample = random.random()
    eps_threshold = sim.EPS_END + (sim.EPS_START - sim.EPS_END) * \
        math.exp(-1. * sim.steps_done / sim.EPS_DECAY)
    sim.steps_done += 1
    if sample > eps_threshold:
        with torch.no_grad():
            # t.max(1) will return largest column value of each row.
            # second column on max result is index of where max element was
            # found, so we pick action with the larger expected reward.
            return sim.policy_net(state).max(1)[1].view(1, 1)
    else:
        return torch.tensor([[random.randrange(sim.n_actions)]], device=sim.device, dtype=torch.long)



import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
import torchvision.transforms as T
from collections import namedtuple, deque
import random

Transition = namedtuple('Transition',
                        ('state', 'action', 'next_state', 'reward'))

class ReplayMemory(object):

    def __init__(self, capacity):
        self.memory = deque([],maxlen=capacity)

    def push(self, *args):
        """Save a transition"""
        self.memory.append(Transition(*args))

    def sample(self, batch_size):
        return random.sample(self.memory, batch_size)

    def __len__(self):
        return len(self.memory)

class DQN_network(nn.Module):

    def __init__(self, h, w, outputs):
        super(DQN_network, self).__init__()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.conv1 = nn.Conv2d(1, 8, kernel_size=1, stride=2)
        self.bn1 = nn.BatchNorm2d(8)
        self.conv2 = nn.Conv2d(8, 16, kernel_size=1, stride=2)
        self.bn2 = nn.BatchNorm2d(16)
        self.conv3 = nn.Conv2d(16, 32, kernel_size=1, stride=2)
        self.bn3 = nn.BatchNorm2d(32)

        # Number of Linear input connections depends on output of conv2d layers
        # and therefore the input image size, so compute it.
        def conv2d_size_out(size, kernel_size = 1, stride = 2):
            return (size - (kernel_size - 1) - 1) // stride  + 1
        convw = conv2d_size_out(conv2d_size_out(conv2d_size_out(w)))
        convh = conv2d_size_out(conv2d_size_out(conv2d_size_out(h)))
        linear_input_size = convw * convh * 32
        self.head = nn.Linear(linear_input_size, outputs)

    # Called with either one element to determine next action, or a batch
    # during optimization. Returns tensor([[left0exp,right0exp]...]).
    def forward(self, x):
        x = x.to(self.device)
        x = F.relu(self.bn1(self.conv1(x)))
        x = F.relu(self.bn2(self.conv2(x)))
        x = F.relu(self.bn3(self.conv3(x)))
        return self.head(x.view(x.size(0), -1))


def save(sim):
    save_path = (
        sim.sim_folder_results+'/' + f"DQN.chkpt"
    )
    torch.save(
        dict(model=sim.target_net),
        save_path,
    )
    print(f"DQN saved to {save_path}")

def load(sim):
    return torch.load(sim.sim_folder_results+'/' f"DQN.chkpt")

def load_exists(sim):
    return os.path.isfile(sim.sim_folder_results+'/' f"DQN.chkpt")

def optimize_model(sim):
    if len(sim.memory) < sim.BATCH_SIZE:
        return
    transitions = sim.memory.sample(sim.BATCH_SIZE)
    # Transpose the batch (see https://stackoverflow.com/a/19343/3343043 for
    # detailed explanation). This converts batch-array of Transitions
    # to Transition of batch-arrays.
    batch = Transition(*zip(*transitions))

    # Compute a mask of non-final states and concatenate the batch elements
    # (a final state would've been the one after which simulation ended)
    non_final_mask = torch.tensor(tuple(map(lambda s: s is not None,
                                          batch.next_state)), device=sim.device, dtype=torch.bool)
    non_final_next_states = torch.cat([s for s in batch.next_state
                                                if s is not None])
    state_batch  = torch.cat(batch.state)
    action_batch = torch.cat(batch.action)
    reward_batch = torch.cat(batch.reward)

    # Compute Q(s_t, a) - the model computes Q(s_t), then we select the
    # columns of actions taken. These are the actions which would've been taken
    # for each batch state according to policy_net
    state_action_values = sim.policy_net(state_batch).gather(1, action_batch)

    # Compute V(s_{t+1}) for all next states.
    # Expected values of actions for non_final_next_states are computed based
    # on the "older" target_net; selecting their best reward with max(1)[0].
    # This is merged based on the mask, such that we'll have either the expected
    # state value or 0 in case the state was final.
    next_state_values = torch.zeros(sim.BATCH_SIZE, device=sim.device)
    next_state_values[non_final_mask] = sim.target_net(non_final_next_states).max(1)[0].detach()
    # Compute the expected Q values
    expected_state_action_values = (next_state_values * sim.GAMMA) + reward_batch

    # Compute Huber loss
    criterion = nn.SmoothL1Loss()
    loss = criterion(state_action_values, expected_state_action_values.unsqueeze(1))

    # Optimize the model
    sim.optimizer.zero_grad()
    loss.backward()
    for param in sim.policy_net.parameters():
        param.grad.data.clamp_(-1, 1)
    sim.optimizer.step()
#endregion
