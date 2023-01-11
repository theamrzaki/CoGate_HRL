import os
import numpy as np
from sklearn.preprocessing import normalize

from assets.helpers import sorters
from assets import delays
from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod,SystemModel

from src.decisions import Delay_Perception_heuristic,Delay_Perception_multi_tier_heuristic
from src.migration import run_migration_if_needed,run_migration_if_needed_no_offloading,log_redundancy_with_perception_intensity,log_redundancy_with_perception_intensity_multi_tier
from src.sender import users_send_data,users_send_data_no_offloading,workers_send_data,workers_send_data_no_offloading


#region state and reward
def get_state_image(users,workers,sim):
    #for normalization --> https://stackoverflow.com/a/44257532
    image = []
    for u in users:
        if u.worker_associated != -1:
            w = workers[u.worker_associated]
            dist_worker_associated_to_ego = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist_worker_associated_to_ego)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            rssi = sim.recieved_rssi[u.id][w.id]
        else:
            dist_worker_associated_to_ego = 0
            next_delay = 0
            rssi = sim.recieved_rssi[u.id][w.id]     
        image.append((dist_worker_associated_to_ego,next_delay,rssi))
    image = np.array(image)
    image = normalize(image, axis=0, norm='max')  
    image = torch.Tensor(image)
    image = torch.reshape(image, (1,1,len(users), 6))
    return image

def get_reward(users,workers,sim):
    delay_list = []
    for u in users:
        if len(u._delays) >0:
            delay_list.append(u._delays[-1])
        else:
            delay_list.append(0)
    delay_list_avg = sorters.get_avg(delay_list)

    rssi_list = []
    for u in users:
        if u.worker_associated != -1:
            w = workers[u.worker_associated]
            rssi = sim.recieved_rssi[u.id][w.id]
            rssi_list.append(rssi)
        else:
            rssi_list.append(0)
    rssi_list_avg = sorters.get_avg(rssi_list)

    penalty_for_exceed = []
    for u in users:
        if u.worker_associated != -1:
            w = workers[u.worker_associated]
            if delays.dist_between_2_devices(u,w) > sim.comm_range_moving:
                penalty_for_exceed.append(-100)
        else:
                penalty_for_exceed.append(0)
    penalty_for_exceed_avg = sorters.get_avg(penalty_for_exceed)

    reward = (-1*0.02*rssi_list_avg) - 0.05*delay_list_avg  + penalty_for_exceed_avg
    return reward
#endregion




def env_step(action,users,workers,sim):

    for u in users:
        base = 0
        for user_id in users:
            prob_weights = action[base:base + len(workers)]
            #print("user", user_id, ":", prob_weights)
            action = np.random.choice(range(len(prob_weights)), p=prob_weights.ravel())  # select action w.r.t the actions prob
            base += len(workers)
            selected_workers = action
    
    #run migration if needed
    run_migration_if_needed(users,workers,selected_workers,sim.log)
    first_offlading = True #to just run first offloading (for case of no migration)

    #vehicle sends new batch of data (emiiter and reciever)
    users_send_data(users,workers,sim.log,sim)

    log_redundancy_with_perception_intensity(users,workers,sim)
    log_used_workers(users,workers,sim)
    path_loss.log_path_loss(users,workers,sim)
                
    for u in users:
        sim.log.sending_data_per_user_per_second_offloading(#per message
                user=u,
                workers=workers,
                sim=sim
            )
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
        memory = deque([],maxlen=capacity)

    def push(self, *args):
        """Save a transition"""
        memory.append(Transition(*args))

    def sample(self, batch_size):
        return random.sample(memory, batch_size)

    def __len__(self):
        return len(memory)

class DQN_network(nn.Module):

    def __init__(self, h, w, outputs):
        super(DQN_network, self).__init__()
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        conv1 = nn.Conv2d(1, 8, kernel_size=1, stride=2)
        bn1 = nn.BatchNorm2d(8)
        conv2 = nn.Conv2d(8, 16, kernel_size=1, stride=2)
        bn2 = nn.BatchNorm2d(16)
        conv3 = nn.Conv2d(16, 32, kernel_size=1, stride=2)
        bn3 = nn.BatchNorm2d(32)

        # Number of Linear input connections depends on output of conv2d layers
        # and therefore the input image size, so compute it.
        def conv2d_size_out(size, kernel_size = 1, stride = 2):
            return (size - (kernel_size - 1) - 1) // stride  + 1
        convw = conv2d_size_out(conv2d_size_out(conv2d_size_out(w)))
        convh = conv2d_size_out(conv2d_size_out(conv2d_size_out(h)))
        linear_input_size = convw * convh * 32
        head = nn.Linear(linear_input_size, outputs)

    # Called with either one element to determine next action, or a batch
    # during optimization. Returns tensor([[left0exp,right0exp]...]).
    def forward(self, x):
        x = x.to(device)
        x = F.relu(bn1(conv1(x)))
        x = F.relu(bn2(conv2(x)))
        x = F.relu(bn3(conv3(x)))
        return head(x.view(x.size(0), -1))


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