import tensorflow.compat.v1 as tf
tf.disable_v2_behavior()
import numpy as np
import time

import os
import numpy as np
from collections import Counter
from random import choices
from sklearn.preprocessing import Normalizer,StandardScaler
from assets import delays


def get_state(users,workers):
    
    users_shape  = len(users)
    usable_users = 15
    users_need_to_offload = []

    capacities = []
    for w in workers:
        capacities.append(w.getcpuFreq())
    scaler_caps = StandardScaler()
    capacities_scaled = scaler_caps.fit_transform(np.array(capacities).reshape(-1,1)).reshape(1,-1)[0].round(decimals=1, out=None)

    
    platoon_score = np.full(shape=(usable_users,usable_users),fill_value=0)
    i_a = -1
    for _,u_a in enumerate(users):
        if u_a.current_mask != 0:
            i_a += 1
            users_need_to_offload.append(u_a)
        i_b = -1
        for _,u_b in enumerate(users):
            if u_b.current_mask != 0:
                i_b += 1
            if u_a.current_mask != 0 and u_b.current_mask!= 0:
                score = u_a.get_utility_user_user(u_b)
                platoon_score[i_a][i_b]= round(score)

    #platoon_score_normalized = Normalizer().fit_transform(platoon_score).round(decimals=1, out=None)
    platoon_score_flatten = platoon_score.flatten()

    reward_per_user = np.array([0 for u in range(15)])
    #state_flattened = np.append(capacities_scaled,platoon_score_flatten)
    #reward_per_user = Normalizer().fit_transform(reward_per_user.reshape(-1, 1)).round(decimals=1, out=None)
    state_flattened = np.append(platoon_score_flatten,reward_per_user)
    return state_flattened,users_need_to_offload

def get_next_state(users,workers,selected_workers,reward_per_user):
    usable_users = 15
    users_need_to_offload = []

    capacities = []
    for w in workers:
        count = 0
        for u,ww in selected_workers.items():
            if ww == w.id:
                count += 1
        if count == 0:
            count =1
        capacities.append(w.getcpuFreq()/(count))
    scaler_caps = StandardScaler()
    capacities_scaled = scaler_caps.fit_transform(np.array(capacities).reshape(-1,1)).reshape(1,-1)[0].round(decimals=1, out=None)

    #--same quality 
    platoon_score = np.full(shape=(usable_users,usable_users),fill_value=0)
    i_a = -1
    for _,u_a in enumerate(users):
        if u_a.current_mask != 0:
            i_a += 1
            users_need_to_offload.append(u_a)
        i_b = -1
        for _,u_b in enumerate(users):
            if u_b.current_mask != 0:
                i_b += 1
            if u_a.current_mask != 0 and u_b.current_mask!= 0:
                score = u_a.get_utility_user_user(u_b)
                platoon_score[i_a][i_b]= round(score)

    #platoon_score_normalized = Normalizer().fit_transform(platoon_score).round(decimals=1, out=None)
    platoon_score_flatten = platoon_score.flatten()

    #state_flattened = np.append(capacities_scaled,platoon_score_flatten)
    #reward_per_user = Normalizer().fit_transform(reward_per_user.reshape(-1, 1)).round(decimals=1, out=None)
    #scaler_caps = StandardScaler()
    #reward_per_user = scaler_caps.fit_transform(np.array(reward_per_user).reshape(-1,1)).reshape(1,-1)[0].round(decimals=1, out=None)

    state_flattened = np.append(platoon_score_flatten,reward_per_user)
    
    return state_flattened




def get_action(workers_shape,users,action_list):
    #users_shape   = total_delay.shape[0]
    #workers_shape = total_delay.shape[1]
    selected_workers = {}
    base = 0
    for _,u in enumerate(users):
        prob_weights = action_list[base:base + (workers_shape + 1)]
        #np.random.choice(range(len(prob_weights)), p=prob_weights.ravel())  # select action w.r.t the actions prob
        
        #population = [1, 2]
        #weights = [0.1, 0.9]
        #c = choices(population, weights)
        #if c[0] == 1:
        #    action = np.random.choice(range(len(prob_weights)), p=prob_weights.ravel())
        #else:
        action = np.argmax(prob_weights)
        
        if action >= workers_shape:
            action = -1
        selected_workers[u] = action
        base += workers_shape + 1
    return selected_workers

def get_delay(u,w):
    dist = delays.dist_between_2_devices(u,w)
    prop_delay = delays.propagation_delay(dist)
    trans_delay = delays.transmission_delay(u,w)
    cpu_delay = delays.computation_delay(u,w)
    total_data_delay = 0
    total_data_delay += prop_delay + trans_delay+ cpu_delay
    return total_data_delay

def get_reward(users,workers,selected_workers,sim):
    reward_per_user = np.full(shape=(15),fill_value=0)
    platoon_score = np.full(shape=(len(users),len(users)),fill_value=-100)
    for i_a,u_a in enumerate(users):
        for i_b,u_b in enumerate(users):
                score = u_a.get_utility_user_user(u_b)
                platoon_score[i_a][i_b]= score

    obj_fn = 0
    for i_a,a in enumerate(users):
        reward_user = 0
        for i in range(len(workers)):
            sum_for_i = sum(get_x(selected_workers,a,i)*get_x(selected_workers,b,i)*(platoon_score[i_a,i_b]) for i_b,b in enumerate(users) if b!=a ) 
            #if exceed_delay(a,selected_workers,workers):
            #    obj_fn +=  0 
            #else:
            obj_fn +=  sum_for_i 
            reward_user += sum_for_i
        reward_per_user[i_a] = reward_user
    
    load = get_load(selected_workers,len(workers),users)
    obj_fn =  (obj_fn)###/(load**2+1)

    pen_deadline = constraint__deadline(users,workers,selected_workers)
    obj_fn = obj_fn #- pen_deadline
    return obj_fn,reward_per_user

def get_x(selected_workers,user,worker_index):
    action = selected_workers[user]
    if int(action) == worker_index:
        return 1
    else:
        return 0

def constraint__deadline(users,workers,selected_workers):
    delay_list = []
    penalty=0
    for u in users:
        action = selected_workers[u]
        if action == -1:
            continue
        w = workers[action]
        delay = get_delay(u,w)
        delay_list.append(delay)
        deadline = u.service.deadline
        if  delay>deadline:
            penalty += 50#*(delay-deadline)
    if len(delay_list) > 0:
        upper_1 = users[0].service.deadline + 0.1
        upper_2 = users[0].service.deadline + 0.3
        max_delay = max(delay_list)
        if max_delay > upper_1 and max_delay < upper_2:
            penalty += (50 * (max_delay - upper_2)) / upper_1-upper_2
        if max_delay > upper_2:
            penalty += 200
    return penalty

def get_load(selected_workers,workers_len,users):
    load_balancing_index = 0 
    for i in range(workers_len):
        total_workload = sum(
                                sum(get_x(selected_workers,a,ww) for a in users) 
                            for ww in range(workers_len))
        sum_of_users_at_worker_i = sum(get_x(selected_workers,a,i) for a in users) 
        load_balancing_index +=  (sum_of_users_at_worker_i - total_workload/(workers_len+1))**2
    load_balancing_index = load_balancing_index/(workers_len+1)
    return load_balancing_index
  

#####################  hyper parameters  ####################
LR_A = 0.0001    # learning rate for actor
LR_C = 0.0002    # learning rate for critic
GAMMA = 0.9     # reward discount
TAU = 0.01      # soft replacement
BATCH_SIZE = 32
OUTPUT_GRAPH = False

###############################  DDPG  ####################################

class DDPG(object):
    def __init__(self, s_dim, users_len, o_dim):
        self.memory_capacity = 20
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
        self.atrain = tf.train.AdamOptimizer(LR_A).minimize(a_loss, var_list=a_params)

        # Critic learn()
        with tf.control_dependencies(target_update):    # soft replacement happened at here
            q_target = self.R + GAMMA * q_
            td_error = tf.losses.mean_squared_error(labels=q_target, predictions=q)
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
