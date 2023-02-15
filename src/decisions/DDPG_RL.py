
import os
import numpy as np
from sklearn.preprocessing import normalize
from collections import Counter
from random import choices
import random

from assets.helpers import sorters
from assets import delays
from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod,SystemModel

from src.migration import run_migration_if_needed,log_redundancy_with_perception_intensity
from src.sender import users_send_data


#region state and reward
def get_state_image(users,workers,sim):
    #for normalization --> https://stackoverflow.com/a/44257532

    user_associated_to_worker = len(users)
    workers_len = len(workers)
    S = np.zeros(len(users)*len(workers)  +   len(users)*len(users))
    count = 0
    #for u in users:
    #    for w in workers:
    #        if u.current_mask != 0:
    #            dist = delays.dist_between_2_devices(u,w)
    #            prop_delay = delays.propagation_delay(dist)
    #            trans_delay = delays.transmission_delay(u,w)
    #            cpu_delay = delays.computation_delay(u,w)
    #            next_delay = prop_delay + trans_delay+ cpu_delay
    #            S[count] = next_delay
    #        else:
    #            S[count] = 0
    #        count += 1
    
    for u in users:
        placement = [1 if i == u.worker_associated else 0 for i,a in enumerate(workers)]
        for p in placement:
            S[count] = p
            count += 1

    #for u in users:
    #    for w in workers:
    #        S[count] = round(delays.dist_between_2_devices(u,w),-1)
    #        count += 1
            
    for ua in users:
        for ub in users:
            if ua.current_mask != 0:
                if ua.get_utility_user_user(ub) > 50:
                    S[count] = 2#round(ua.get_utility_user_user(ub),-1)
                else:
                    S[count] = 1
            else:
                    S[count] = 0
            count += 1

    sim.last_state = S
    return S

def get_reward(users,workers,sim):
    #region trials
    #delay_list = []
    #for u in users:
    #    w = workers[u.worker_associated]
    #    #if len(u._delays) <700:
    #    delay_list.append(1000/u._delays[-1])
    #    #else:
    #    #    delay_list.append(-100)
    #delay_list_avg = sorters.get_avg(delay_list)

    #association_quality_list = []
    #for u in users:
    #    qual = sim.association_quality[u.id]
    #    association_quality_list.append(qual)
    #association_quality_list_avg = sorters.get_avg_no_neg_one(association_quality_list)
    #len_vehicles = []
    #for w in workers:
    #        len_vehicles.append(len(w.vehicle_list))
    ##association_quality_list_avg = max(len_vehicles)
    #reward = max(len_vehicles)/ Counter(len_vehicles)[max(len_vehicles)]#-(min(len_vehicles)/ Counter(len_vehicles)[min(len_vehicles)])
    #least_common,num_least_common = Counter(len_vehicles).most_common()[-1]
    #if least_common == 0:
    #    least_common = 0.1
    #dist_list = []
    #for u in users:
    #    w = workers[u.worker_associated]
    #    dist = 100-delays.dist_between_2_devices(u,w)
    #    dist_list.append(dist)
    #dist_list_avg = sorters.get_avg(dist_list)
    #print(reward,"max(len_vehicles): "+str(max(len_vehicles))," * " + str(Counter(len_vehicles)[max(len_vehicles)]))
    
    #print(reward)
    #endregion

    #len_vehicles = []
    #for w in workers:
    #        len_vehicles.append(len(w.vehicle_list))
    #reward = max(len_vehicles)/ Counter(len_vehicles)[max(len_vehicles)]
    reward = 0
    for u in users:
        qual = sim.association_quality[u.id]
        if qual > 70 and qual <100:
            reward+=2
        elif qual > 50 and qual<70:
            reward+=1
        else:
            reward -=1
    return reward
#endregion




def env_step(a,users,workers,sim):
    selected_workers = {}
    for u in users:
        base = 0
        for user_id in users:
            prob_weights = a[base:base + len(workers)]
            action = np.random.choice(range(len(prob_weights)), p=prob_weights.ravel())  # select action w.r.t the actions prob
            #np.argmax(prob_weights)

            #population = [1, 2]
            #weights = [0.1, 0.9]
            #c = choices(population, weights)
            #if c[0] == 1:
            #    action = random.randint(0,len(workers)-1)
            #if delays.dist_between_2_devices(u,workers[action]) > sim.comm_range_moving:
            #    selected_workers[user_id] = -1
            #else:
            #print("user", user_id, ":", prob_weights)
            selected_workers[user_id] = action
            base += len(workers)
            
    
    #run migration if needed
    run_migration_if_needed(users,workers,selected_workers,sim.log)
    first_offlading = True #to just run first offloading (for case of no migration)

    #vehicle sends new batch of data (emiiter and reciever)
    users_send_data(users,workers,sim.log,sim)

    log_redundancy_with_perception_intensity(users,workers,sim)
    #log_used_workers(users,workers,sim)
    #path_loss.log_path_loss(users,workers,sim)
                

    reward = get_reward(sim.users,sim.workers,sim)
    return reward





import math

#region DQN network
def select_action(state,sim):
    global steps_done
    sample = random.random()
    eps_threshold = sim.EPS_END + (sim.EPS_START - sim.EPS_END) * \
        math.exp(-1. * sim.steps_done / sim.EPS_DECAY)
    sim.steps_done += 1
    #if sample > eps_threshold:
    with torch.no_grad():
        # t.max(1) will return largest column value of each row.
        # second column on max result is index of where max element was
        # found, so we pick action with the larger expected reward.
        return sim.policy_net(state)#.max(1)[1].view(1, 1)
    #else:
    #    return torch.tensor([[random.randrange(sim.n_actions)]], device=sim.device, dtype=torch.long)



import tensorflow.compat.v1 as tf
tf.disable_v2_behavior()
import numpy as np
import time

#####################  hyper parameters  ####################
LR_A = 0.001    # learning rate for actor
LR_C = 0.001    # learning rate for critic
GAMMA = 0.9     # reward discount
TAU = 0.05      # soft replacement
BATCH_SIZE = 10
OUTPUT_GRAPH = False

###############################  DDPG  ####################################


class DDPG(object):
    def __init__(self, s_dim, users_len, o_dim):
        self.memory_capacity = 10
        # dimension
        self.s_dim = s_dim
        self.a_dim = o_dim#r_dim + b_dim + o_dim
        self.r_dim = users_len
        self.b_dim = 0
        self.o_dim = o_dim
        # self.a_bound
        self.r_bound = 0
        self.b_bound = 0
        # S, S_, R
        self.S = tf.placeholder(tf.float32, [None, s_dim], 's')
        self.S_ = tf.placeholder(tf.float32, [None, s_dim], 's_')
        self.R = tf.placeholder(tf.float32, [None, 1], 'r')
        # memory
        self.memory = np.zeros((self.memory_capacity, s_dim * 2 + self.a_dim + 1), dtype=np.float32)  # s_dim + a_dim + r + s_dim
        self.pointer = 0
        # session
        self.sess = tf.Session()

        # define the input and output
        self.a = self._build_a(self.S,)
        q = self._build_c(self.S, self.a, )

        # replaced target parameters with the trainning  parameters for every step
        a_params = tf.get_collection(tf.GraphKeys.TRAINABLE_VARIABLES, scope='Actor')
        c_params = tf.get_collection(tf.GraphKeys.TRAINABLE_VARIABLES, scope='Critic')
        ema = tf.train.ExponentialMovingAverage(decay=1 - TAU)          # soft replacement
        def ema_getter(getter, name, *args, **kwargs):
            return ema.average(getter(name, *args, **kwargs))
        # update the weight for every step
        target_update = [ema.apply(a_params), ema.apply(c_params)]      # soft update operation
        a_ = self._build_a(self.S_, reuse=True, custom_getter=ema_getter)   # replaced target parameters
        q_ = self._build_c(self.S_, a_, reuse=True, custom_getter=ema_getter)

        # Actor learn()
        a_loss = - tf.reduce_mean(q)  # maximize the q
        print("a_loss: " , a_loss)
        self.atrain = tf.train.AdamOptimizer(LR_A).minimize(a_loss, var_list=a_params)

        # Critic learn()
        with tf.control_dependencies(target_update):    # soft replacement happened at here
            q_target = self.R + GAMMA * q_
            td_error = tf.losses.mean_squared_error(labels=q_target, predictions=q)
            print("td_error: ",td_error)
            self.ctrain = tf.train.AdamOptimizer(LR_C).minimize(td_error, var_list=c_params)

        self.sess.run(tf.global_variables_initializer())

        if OUTPUT_GRAPH:
            tf.summary.FileWriter("logs/", self.sess.graph)

    def choose_action(self, s):
        return self.sess.run(self.a, {self.S: s[np.newaxis, :]})[0]

    def learn(self):
        indices = np.random.choice(self.memory_capacity, size=BATCH_SIZE)
        bt = self.memory[indices, :]
        bs = bt[:, :self.s_dim]
        ba = bt[:, self.s_dim: self.s_dim + self.a_dim]
        br = bt[:, -self.s_dim - 1: -self.s_dim]
        bs_ = bt[:, -self.s_dim:]

        self.sess.run(self.atrain, {self.S: bs})
        self.sess.run(self.ctrain, {self.S: bs, self.a: ba, self.R: br, self.S_: bs_})

    def store_transition(self, s, a, r, s_):
        transition = np.hstack((s, a, [r], s_))
        index = self.pointer % self.memory_capacity  # replace the old memory with new memory
        self.memory[index, :] = transition
        self.pointer += 1

    def _build_a(self, s, reuse=None, custom_getter=None):
        trainable = True if reuse is None else False
        with tf.variable_scope('Actor', reuse=reuse, custom_getter=custom_getter):
            n_l = 50
            net = tf.layers.dense(s, n_l, activation=tf.nn.relu, name='l1', trainable=trainable)
            ## resource ( 0 - r_bound)
            #layer_r0 = tf.layers.dense(net, n_l, activation=tf.nn.relu, name='r_0', trainable=trainable)
            #layer_r1 = tf.layers.dense(layer_r0, n_l, activation=tf.nn.relu, name='r_1', trainable=trainable)
            #layer_r2 = tf.layers.dense(layer_r1, n_l, activation=tf.nn.relu, name='r_2', trainable=trainable)
            #layer_r3 = tf.layers.dense(layer_r2, n_l, activation=tf.nn.relu, name='r_3', trainable=trainable)
            #layer_r4 = tf.layers.dense(layer_r3, self.r_dim, activation=tf.nn.relu, name='r_4', trainable=trainable)

            ## bandwidth ( 0 - b_bound)
            #layer_b0 = tf.layers.dense(net, n_l, activation=tf.nn.relu, name='b_0', trainable=trainable)
            #layer_b1 = tf.layers.dense(layer_b0, n_l, activation=tf.nn.relu, name='b_1', trainable=trainable)
            #layer_b2 = tf.layers.dense(layer_b1, n_l, activation=tf.nn.relu, name='b_2', trainable=trainable)
            #layer_b3 = tf.layers.dense(layer_b2, n_l, activation=tf.nn.relu, name='b_3', trainable=trainable)
            #layer_b4 = tf.layers.dense(layer_b3, self.b_dim, activation=tf.nn.relu, name='b_4', trainable=trainable)

            # offloading (probability: 0 - 1)
            # layer
            layer = [["layer"+str(user_id)+str(layer) for layer in range(4)] for user_id in range(self.r_dim)]
            # name
            name = [["layer"+str(user_id) + str(layer) for layer in range(4)] for user_id in range(self.r_dim)]
            # user
            user = ["user"+str(user_id) for user_id in range(self.r_dim)]
            # softmax
            softmax = ["softmax"+str(user_id) for user_id in range(self.r_dim)]
            for user_id in range(self.r_dim):
                layer[user_id][0] = tf.layers.dense(net, n_l, activation=tf.nn.relu, name=name[user_id][0], trainable=trainable)
                layer[user_id][1] = tf.layers.dense(layer[user_id][0], n_l, activation=tf.nn.relu, name=name[user_id][1], trainable=trainable)
                layer[user_id][2] = tf.layers.dense(layer[user_id][1], n_l, activation=tf.nn.relu, name=name[user_id][2], trainable=trainable)
                layer[user_id][3] = tf.layers.dense(layer[user_id][2], (self.o_dim/self.r_dim), activation=tf.nn.relu, name=name[user_id][3], trainable=trainable)
                user[user_id] = tf.nn.softmax(layer[user_id][3], name=softmax[user_id])

            # concate
            #a = tf.concat([layer_r4, layer_b4], 1)
            for user_id in range(self.r_dim):
                if user_id == 0:
                    a = user[user_id]
                else:
                    a = tf.concat([a, user[user_id]], 1)
            return a

    def _build_c(self, s, a, reuse=None, custom_getter=None):
        trainable = True if reuse is None else False
        # Q value (0 - inf)
        with tf.variable_scope('Critic', reuse=reuse, custom_getter=custom_getter):
            n_l = 50
            w1_s = tf.get_variable('w1_s', [self.s_dim, n_l], trainable=trainable)
            w1_a = tf.get_variable('w1_a', [self.a_dim, n_l], trainable=trainable)
            b1 = tf.get_variable('b1', [1, n_l], trainable=trainable)
            net_1 = tf.nn.relu(tf.matmul(s, w1_s) + tf.matmul(a, w1_a) + b1)
            net_2 = tf.layers.dense(net_1, n_l, activation=tf.nn.relu, trainable=trainable)
            net_3 = tf.layers.dense(net_2, n_l, activation=tf.nn.relu, trainable=trainable)
            net_4 = tf.layers.dense(net_3, n_l, activation=tf.nn.relu, trainable=trainable)
            return tf.layers.dense(net_4, 1, activation=tf.nn.relu, trainable=trainable)  # Q(s,a)
