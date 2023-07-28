from __future__ import print_function

import os
import copy
import numpy as np
from sklearn.preprocessing import normalize
from collections import Counter
from random import choices
import random
import math
import tensorflow.compat.v1 as tf
import numpy as np
from sklearn.preprocessing import Normalizer,StandardScaler

from assets.helpers import sorters
from assets import delays
from entities.user import user
from entities.worker import worker
from entities.type import Worker_Type,SolveMethod,SystemModel

from src.migration import log_redundancy_with_perception_intensity
from src.sender import users_send_data

"""

users_shape = len(self.users)
platoon_score = np.full(shape=(users_shape,users_shape),fill_value=0.0)
for i_a,u_a in enumerate(self.users):
    for i_b,u_b in enumerate(self.users):
        platoon_score[i_a][i_b]=u_a.get_utility_user_user(u_b)
scaler = StandardScaler()
scaled = scaler.fit_transform(platoon_score)
total_delay_flatten = scaled.flatten()
"""
#region state and reward
def get_state(users,workers):
    
    users_shape  = len(users)
    usable_users = 15
    users_need_to_offload = []
    total_delay = np.full(shape=(usable_users,len(workers)+1),fill_value=0)

    i_u = 0
    for _,u in enumerate(users):
        if u.current_mask != 0:
            for j,w in enumerate(workers):
                next_delay = 0
                #------------next step-------------#
                dist = delays.dist_between_2_devices(u,w)
                prop_delay = delays.propagation_delay(dist)
                trans_delay = delays.transmission_delay(u,w)
                cpu_delay = delays.computation_delay(u,w)
                next_delay = prop_delay + trans_delay+ cpu_delay
                
                #--------total delay---------------#
                total_delay[i_u][j] = round(next_delay,-1) 
            i_u+=1
    total_delay = np.array(total_delay)
    #scaler = StandardScaler()
    total_delay_normalized = Normalizer().fit_transform(total_delay)
    total_delay_flatten = total_delay_normalized.flatten()

    capacities = []
    for w in workers:
        capacities.append(int(w.getCapacity(users[0].service.deadline/1000)))
    scaler_caps = StandardScaler()
    capacities_scaled = scaler_caps.fit_transform(np.array(capacities).reshape(-1,1)).reshape(1,-1)[0].round(decimals=1, out=None)

    #dist = np.full(shape=(users_shape,users_shape),fill_value=0.0)
    #for i_a,u_a in enumerate(users):
    #    for i_b,u_b in enumerate(users):
    #        dist[i_a][i_b] = delays.dist_between_2_devices(u_a,u_b)

    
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
    #platoon_score_np = np.array(platoon_score)

    #rows=np.where(platoon_score_np[:,0]!=-100)
    #platoon_score_usable = platoon_score_np[rows]
    #platoon_score_usable =  np.concatenate((platoon_score_usable , np.array([[-100]*usable_users]*usable_users)))[:usable_users]
    
    #scaler = StandardScaler()
    #scaled = scaler.fit_transform(platoon_score)
    platoon_score_normalized = Normalizer().fit_transform(platoon_score).round(decimals=1, out=None)
    platoon_score_flatten = platoon_score_normalized.flatten()

    #scaler_for_dist = StandardScaler()
    #dist_scaled = scaler_for_dist.fit_transform(dist)
    #dist_scaled_flatten = dist_scaled.flatten()
    #state_flattened = np.append(platoon_score_flatten,total_delay_flatten)
    #state_flattened = np.append(users[0].service.deadline/1000,state_flattened)
    ##state_flattened = np.append(capacities_scaled,platoon_score_flatten)
    return platoon_score_flatten,users_need_to_offload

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
    
def get_action(workers_shape,users,m):
    #users_shape   = total_delay.shape[0]
    #workers_shape = total_delay.shape[1]
    selected_workers = {}
    base = 0
    for _,u in enumerate(users):
        prob_weights = m[0][base:base + (workers_shape + 1)]
        #np.random.choice(range(len(prob_weights)), p=prob_weights.ravel())  # select action w.r.t the actions prob
        
        population = [1, 2]
        weights = [0.1, 0.9]
        c = choices(population, weights)
        if c[0] == 1:
            action = np.random.choice(range(len(prob_weights)), p=prob_weights.ravel())
        else:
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

def get_x(selected_workers,user,worker_index):
    action = selected_workers[user]
    if int(action) == worker_index:
        return 1
    else:
        return 0

def constraint__deadline(users,workers,selected_workers):
    penalty=0
    for u in users:
        action = selected_workers[u]
        if action == -1:
            continue
        w = workers[action]
        delay = get_delay(u,w)
        deadline = u.service.deadline
        if  delay>deadline:
            penalty += 100#*(delay-deadline)
    return penalty

def exceed_delay(u,selected_workers,workers):
    action = selected_workers[u]
    if action == -1:
        return False
    w = workers[action]
    delay = get_delay(u,w)
    deadline = u.service.deadline
    if delay > deadline:
        return True
    else:
        return False
    
def get_reward(users,workers,selected_workers,sim):
    platoon_score = np.full(shape=(len(users),len(users)),fill_value=-100)
    for i_a,u_a in enumerate(users):
        for i_b,u_b in enumerate(users):
                score = u_a.get_utility_user_user(u_b)
                platoon_score[i_a][i_b]= score

    obj_fn = 0
    for i_a,a in enumerate(users):
        for i in range(len(workers)):
            sum_for_i = sum(get_x(selected_workers,a,i)*get_x(selected_workers,b,i)*(platoon_score[i_a,i_b]) for i_b,b in enumerate(users) if b!=a ) 
            #if exceed_delay(a,selected_workers,workers):
            #    obj_fn +=  0 
            #else:
            obj_fn +=  sum_for_i 
    
    load = get_load(selected_workers,len(workers),users)
    obj_fn =  (obj_fn)###/(load**2+1)

    pen_deadline = constraint__deadline(users,workers,selected_workers)
    obj_fn = obj_fn ##- pen_deadline
    return obj_fn




def get_reward_old(users,workers,selected_workers,sim):
    reward = 0
    all_perception = []
    for u in users:
        if u.worker_associated != -1 and u.start:
            action = selected_workers[u]
            w = workers[action]

            helper_vehicles = copy.deepcopy(w.vehicle_list)

            if len(helper_vehicles)>0:
                non_zero_percentage_all = u.add_relative_perception_view(helper_vehicles,sim.perception_range,sim=sim)
            else:
                non_zero_percentage_all = 0#take ego

            just_ego_vehicles = []
            for h in helper_vehicles:
                if h.id == u.id:
                    just_ego_vehicles.append(h)
            if len(just_ego_vehicles)>0:
                non_zero_percentage_ego = u.add_relative_perception_view(just_ego_vehicles,sim.perception_range,False,sim=sim)
                if len(helper_vehicles)==0:
                    non_zero_percentage_all=non_zero_percentage_ego
            penalty = 0
            if get_if_exceed_delay(u,w):
                penalty += -10
                pass
                
            reward += round(non_zero_percentage_all,-1) - penalty
            #if non_zero_percentage_all >30 and non_zero_percentage_all <40:
            #    reward += 10
            #elif non_zero_percentage_all >40 and non_zero_percentage_all <50:
            #    reward += 20
            #elif non_zero_percentage_all >50:
            #    reward += 100
            #reward -= penalty
            ##elif non_zero_percentage_all > 60:
            ##    reward_perception = non_zero_percentage_all *2
            #else: 
            #    reward_perception = non_zero_percentage_all
            #reward_perception = non_zero_percentage_all
            all_perception.append(non_zero_percentage_all)
            #reward += non_zero_percentage_all #+ penalty
    cooperating_users_at_workers = Counter(list(selected_workers.values())).values()
    #percpetion_inten = sum(cooperating_users_at_workers)/len(cooperating_users_at_workers)
    #if percpetion_inten <2:
    #    reward -= 20
    #for w in cooperating_users_at_workers:
    #    if w >=3 :
    #        reward +=20
    #    else:
    #        reward -=20
    #avg_percpetion = sum(all_perception) 
    #reward += round(avg_percpetion,-1)
    #reward = math.pow(3, avg_percpetion/100)
    #if avg_percpetion < 50:
    #    reward -= 20
    #else:
    #    reward += 20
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



# DNN network for memory
class MemoryDNN:
    def __init__(
        self,
        net,
        users,
        tasks,
        net_num,
        learning_rate = 0.01,
        training_interval=10,
        batch_size=128,
        memory_size=1024,
        output_graph=False
    ):
        # net: [n_input, n_hidden_1st, n_hidded_2ed, n_output]
        assert(len(net) is 4) # only 4-layer DNN

        self.net = net
        self.users = users
        self.tasks = tasks
        self.net_num=net_num
        self.training_interval = training_interval # learn every #training_interval
        self.lr = learning_rate
        self.batch_size = batch_size
        self.memory_size = memory_size

        # stored # memory entry
        self.memory_counter = 1
        self.m_pred=[]
        self.loss=[]
        self.train_op=[]
        self.cost_his=[[] for i in range(self.net_num)]

        # reset graph
        #tf.reset_default_graph()
        tf.compat.v1.reset_default_graph()

        # initialize zero memory [h, m]
        self.memory = np.zeros((self.memory_size, self.net[0]+ self.net[-1]))
        # construct memory network
        self._build_net()

        self.sess = tf.Session()

        # for tensorboard
        if output_graph:
            # $ tensorboard --logdir=logs
            # tf.train.SummaryWriter soon be deprecated, use following
            tf.summary.FileWriter("logs/", self.sess.graph)

        self.sess.run(tf.global_variables_initializer())


    def _build_net(self):
        def build_layers(h, c_names, net, w_initializer, b_initializer):
            #with tf.variable_scope('l1'):
            #    w1 = tf.get_variable('w1', [net[0], net[1]], initializer=w_initializer, collections=c_names)
            #    b1 = tf.get_variable('b1', [1, self.net[1]], initializer=b_initializer, collections=c_names)
            #    net_net = tf.nn.softmax(tf.matmul(h, w1) + b1)
                #print(w1.name)
            #with tf.variable_scope('l2'):
            #    w2 = tf.get_variable('w2', [net[1], net[2]], initializer=w_initializer, collections=c_names)
            #    b2 = tf.get_variable('b2', [1, net[2]], initializer=b_initializer, collections=c_names)
            #    l2 = tf.nn.relu(tf.matmul(l1, w2) + b2)

            with tf.variable_scope('M'):
                #w3 = tf.get_variable('w3', [net[2], net[3]], initializer=w_initializer, collections=c_names)
                #b3 = tf.get_variable('b3', [1, net[3]], initializer=b_initializer, collections=c_names)
                #net_net = tf.matmul(l2, w3) + b3
                # offloading (probability: 0 - 1)
                trainable = True 
                n_l = 10
                net_net   = tf.layers.dense(h, 150,  name='l1', trainable=trainable)
                #net_net_2 = tf.layers.dense(net_net, 100,  name='l2', trainable=trainable)
                net_net_3 = tf.layers.dense(net_net, 50,  name='l3', trainable=trainable)

                ###net_net   = tf.keras.layers.Conv2D(2, 3, activation='relu', input_shape=h.shape)(h)
                # layer
                layer = [["layer"+str(user_id)+str(layer) for layer in range(4)] for user_id in range(self.users)]
                # name
                name = [["layer"+str(user_id) + str(layer) for layer in range(4)] for user_id in range(self.users)]
                # user
                user = ["user"+str(user_id) for user_id in range(self.users)]
                softmax = ["softmax"+str(user_id) for user_id in range(self.users)]
                trainable = True
                for user_id in range(self.users):
                    #layer[user_id][0] = tf.layers.dense(net_net, net[2], activation=tf.nn.relu, name=name[user_id][0], trainable=trainable)
                    #layer[user_id][1] = tf.layers.dense(layer[user_id][0], self.tasks, activation=tf.nn.relu, name=name[user_id][1], trainable=trainable)
                    
                    layer[user_id][0] = tf.layers.dense(net_net_3, 10,  name=name[user_id][0], trainable=trainable)
                    layer[user_id][1] = tf.layers.dense(layer[user_id][0], self.tasks+1,  name=name[user_id][3], trainable=trainable)

                    
                    user[user_id] = tf.nn.softmax(layer[user_id][1], name=softmax[user_id])

                # concate
                #a = tf.concat([layer_r4, layer_b4], 1)
                for user_id in range(self.users):
                    if user_id == 0:
                        out = user[user_id]
                    else:
                        out = tf.concat([out, user[user_id]], 1)
            return out

        tf.disable_v2_behavior() 
        # ------------------ build memory_net ------------------
        self.h = tf.placeholder(tf.float32, [None, self.net[0]], name='h')  # input
        self.m = tf.placeholder(tf.float32, [None, self.net[-1]], name='mode')  # for calculating loss
        self.is_train = tf.placeholder("bool") # train or evaluate
        for i in range(self.net_num):
            with tf.variable_scope('memory%d_net'%i):
                w_initializer, b_initializer = \
                    tf.random_normal_initializer(0., 1/self.net[0]), tf.constant_initializer(0)  # config of layers
                self.m_pred.append(build_layers(self.h, ['memory%d_net_params'%i, tf.GraphKeys.GLOBAL_VARIABLES], self.net, w_initializer, b_initializer))
            with tf.variable_scope('loss%d'%i):
                self.loss.append(tf.reduce_mean(tf.nn.sigmoid_cross_entropy_with_logits(labels = self.m, logits = self.m_pred[i])))
            with tf.variable_scope('train%d'%i):
                self.train_op.append(tf.train.AdamOptimizer(self.lr, 0.09).minimize(self.loss[i]))

    def remember(self, h, m):
        # replace the old memory with new memory
        idx = self.memory_counter % self.memory_size
        self.memory[idx, :] = np.hstack((h,m))

        self.memory_counter += 1

    def encode(self, h, m):
        # encoding the entry
        self.remember(h, m)
        # train the DNN every 10 step
        if self.memory_counter>=10 and self.memory_counter % self.training_interval == 0:
            cost = self.learn()
            return cost
        return -1
    
    def learn(self):
        # sample batch memory from all memory
        sample_index=[]
        batch_memory=[]
        h_train=[]
        m_train=[]
        learning_cost = []
        if self.memory_counter > self.memory_size:
            for j in range(self.net_num):
                sample_index.append(np.random.choice(self.memory_size, size=self.batch_size))
        else:
            for j in range(self.net_num):
                sample_index.append(np.random.choice(self.memory_counter, size=self.batch_size))
        for j in range(self.net_num):
            batch_memory.append(self.memory[sample_index[j], :])
            h_train.append(batch_memory[j][:, 0: self.net[0]])
            m_train.append(batch_memory[j][:, self.net[0]:])
            _, cost = self.sess.run([self.train_op[j], self.loss[j]],
                                         feed_dict={self.h: h_train[j], self.m: m_train[j]})
            assert(cost >0)
            self.cost_his[j].append(cost)
            learning_cost.append(cost)
        return sorters.get_avg(learning_cost)

    def decode(self, h):
        # to have batch dimension when feed into tf placeholder
        m_list = []
        h = h[np.newaxis, :]
        for k in range(self.net_num):
            m_pred = self.sess.run(self.m_pred[k], feed_dict={self.h: h})
            m_list.append(m_pred)
        #self.knm(m_pred[0], k)

        return m_list

    #def get_action(workers_shape,users,m):
    #    #users_shape   = total_delay.shape[0]
    #    #workers_shape = total_delay.shape[1]
    #    selected_workers = {}
    #    base = 0
    #    for _,u in enumerate(users):
    #        prob_weights = m[0][base:base + workers_shape]
    #        action = np.argmax(prob_weights)#np.random.choice(range(len(prob_weights)), p=prob_weights.ravel())  # select action w.r.t the actions prob
    #        selected_workers[u] = action
    #        base += workers_shape
    #    return selected_workers

    def knm(self, m, k = 1):
        # return k order-preserving binary actions
        m_list = []
        # generate the ﬁrst binary ofﬂoading decision with respect to equation (8)
        m_list.append(1*(m>0.5))
        
        if k > 1:
            # generate the remaining K-1 binary ofﬂoading decisions with respect to equation (9)
            m_abs = abs(m-0.5)
            idx_list = np.argsort(m_abs)[:k-1]
            for i in range(k-1):
                if m[idx_list[i]] >0.5:
                    # set the \hat{x}_{t,(k-1)} to 0
                    m_list.append(1*(m - m[idx_list[i]] > 0))
                else:
                    # set the \hat{x}_{t,(k-1)} to 1
                    m_list.append(1*(m - m[idx_list[i]] >= 0))

        return m_list
    def plot_cost(self):
        import matplotlib.pyplot as plt
        colors ="bgrcmykw"
        for p in range(self.net_num):
            plt.plot(np.arange(len(self.cost_his[p])), self.cost_his[p],colors[np.random.randint(0,8)])
        plt.ylabel('Cost of MemoryDNN')
        plt.xlabel('training steps')
        plt.show()
