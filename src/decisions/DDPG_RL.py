"""
import os
import numpy as np
from sklearn.preprocessing import normalize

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
    
    dist_dim = len(users)*len(workers)
    delay_dim = len(users)*len(workers)
    qual_dim = len(users)*len(workers)
    pi_dim = len(workers)  
    S = np.zeros(dist_dim+qual_dim+pi_dim)
    count = 0
    for u in users:
        for w in workers:
            dist_worker_associated_to_ego = delays.dist_between_2_devices(u,w)
            #if dist_worker_associated_to_ego <= sim.comm_range_moving:
            #    S[count] = dist_worker_associated_to_ego/1000
            #else:
            #    S[count] = -10
            S[count] = dist_worker_associated_to_ego/1000
            count += 1

    #for u in users:
    #    for w in workers:
    #        dist_worker_associated_to_ego = delays.dist_between_2_devices(u,w)
    #        if dist_worker_associated_to_ego <= sim.comm_range_moving:
    #            S[count] = 10
    #        else:
    #            S[count] = 0.0001
    #        count += 1

    #for u in users:
    #    for w in workers:
    #        dist_worker_associated_to_ego = delays.dist_between_2_devices(u,w)
    #        prop_delay = delays.propagation_delay(dist_worker_associated_to_ego)
    #        trans_delay = delays.transmission_delay(u,w)
    #        cpu_delay = delays.computation_delay(u,w)
    #        next_delay = (prop_delay + trans_delay+ cpu_delay)*0.002
    #        S[count] = next_delay
    #        count += 1

    #for u in users:
    #    for w in workers:        
    #        association_quality = (sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id])/100
    #        S[count] = association_quality
    #        count += 1
    
    for w in workers:        
            S[count] = len(w.vehicle_list)
            count += 1
    sim.last_state = S
    return S

def _diff_delay(users:list[user],workers:list[worker]):
    total_delay = [ [0.0]*len(workers) for i in users]

    for i,u in enumerate(users):
        #------------current step------------------#
        current_worker = workers[u.worker_associated]
        dist = delays.dist_between_2_devices(u,current_worker)
        prop_delay = delays.propagation_delay(dist)
        trans_delay = delays.transmission_delay(u,current_worker)
        cpu_delay = delays.computation_delay(u,current_worker)
        current_delay = prop_delay + trans_delay+ cpu_delay

        for j,w in enumerate(workers):
            next_delay = 0
            
            #------------next step-------------#
            dist = delays.dist_between_2_devices(u,w)
            prop_delay = delays.propagation_delay(dist)
            trans_delay = delays.transmission_delay(u,w)
            cpu_delay = delays.computation_delay(u,w)
            next_delay = prop_delay + trans_delay+ cpu_delay
            
            #--------total delay---------------#
            total_delay[i][j] = (current_delay - next_delay)*0.02
    
    return np.array(total_delay)
def get_reward(users,workers,sim):
    #vehicle_list = []
    #for w in workers:
    #    vehicle_list.append(len(w.vehicle_list))
    #vehicle_list_avg = sum(vehicle_list)

    delay_list = []
    for u in users:
        w = workers[u.worker_associated]
        if delays.dist_between_2_devices(u,w) < sim.comm_range_moving:
            if len(u._delays) >0:
                delay_list.append(u._delays[-1])
            else:
                delay_list.append(0)
        else:
            delay_list.append(1000)
    delay_list_avg = sorters.get_avg(delay_list)

    #association_quality_list = []
    #for u in users:
    #    if u.worker_associated != -1:
    #        w = workers[u.worker_associated]
    #        qual = sim.association_quality[u.id][w.id]
    #        if qual < 35:
    #            qual = -100
    #        association_quality_list.append(qual)
    #association_quality_list_avg = sum(association_quality_list)
    dist_list = [] 
    vehicle_list = [] 
    num_no_assiged = 0
    penalty_for_exceed = []
    for u in users:
        if u.worker_associated != -1:
            w = workers[u.worker_associated]

            #if delays.dist_between_2_devices(u,w) > sim.comm_range_moving:
            #    penalty_for_exceed.append(-100)
            #else:
            #    penalty_for_exceed.append(sim.comm_range_moving - delays.dist_between_2_devices(u,w))
            #    num_within+=1
            dist_list.append(delays.dist_between_2_devices(u,w))
            vehicle_list.append(len(w.vehicle_list))
            penalty_for_exceed.append((sim.association_quality[u.id][w.id]/sim.association_quality_number_of_updates[u.id][w.id]))
        #else:
        #    penalty_for_exceed.append(sim.comm_range_moving - delays.dist_between_2_devices(u,w))
        #    num_no_assiged+=1
    penalty_for_exceed_avg = sorters.get_avg(vehicle_list)

    reward = penalty_for_exceed_avg #+ sorters.get_avg(vehicle_list)# -sim.last_reward
    #sim.last_reward = reward
    print(reward,penalty_for_exceed_avg,sorters.get_avg(dist_list),sorters.get_avg(vehicle_list))
    return reward
#endregion




def env_step(a,users,workers,sim):
    selected_workers = {}
    for u in users:
        base = 0
        for user_id in users:
            prob_weights = a[base:base + len(workers)]
            action = np.random.choice(range(len(prob_weights)), p=prob_weights.ravel())  # select action w.r.t the actions prob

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
                
    for u in users:
        sim.log.sending_data_per_user_per_second_offloading(#per message
                user=u,
                workers=workers,
                sim=sim
            )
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
LR_A = 0.0001    # learning rate for actor
LR_C = 0.0001    # learning rate for critic
GAMMA = 0.9     # reward discount
TAU = 0.05      # soft replacement
BATCH_SIZE = 32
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
"""