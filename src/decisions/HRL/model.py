import torch
import collections
import random, numpy as np, torch
nn = torch.nn
F = torch.nn.functional
optim = torch.optim
from src.decisions.HRL.Delay_Perception_Quality_utility_HRL import num_workers_global
from src.decisions.HRL.Delay_Perception_Quality_utility_HRL import with_bids

class EpisodeBuffer:
  def __init__(self):
    self.transitions = []

  def put(self, transition):
    self.transitions.append(transition)

  def sample(self, lookup_step=None, idx=None):
    tr = self.transitions
    if idx is not None: tr = tr[idx:idx+lookup_step]
    return list(map(np.array, zip(*tr)))# [T, (o,a,r,n,d), A, I] --> [(o,a,r,n,d), T, A, I]

  def __len__(self):
    return len(self.transitions)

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
        if i!= 4:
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
        else:#reward = reward of agents + reward of top level
          for j in range(self.n_agents+1):
            inner_list_2 = []
            for ep in sample:
              inner_list_2.append(ep[i][:,j])
            inner_list_1.append(inner_list_2)
        D.append(inner_list_1)
    low_obs, high_obs, low_action, high_action, reward_total, n_low_obs, n_high_obs, done_mask = D

    cv = lambda ten, dty: torch.tensor(ten, dtype=dty).reshape(self.n_agents, B, T, -1).to(device)
    low_obs, n_low_obs = map(lambda x: cv(x, torch.float), [low_obs, n_low_obs])
    low_action = cv(low_action, torch.long)
    done_mask = cv(done_mask, torch.float)
    
    cv_1 = lambda ten, dty: torch.tensor(ten, dtype=dty).reshape(1, B, T, -1).to(device)
    high_obs, n_high_obs = map(lambda x: cv_1(x, torch.float), [high_obs, n_high_obs])
    high_action = torch.tensor(high_action,dtype=torch.long).reshape(1, B, T, -1).to(device)
    
    cv_2 = lambda ten, dty: torch.tensor(ten, dtype=dty).reshape(self.n_agents+1, B, T, -1).to(device)
    reward_total = cv_2(reward_total, torch.long)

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



class DuelingLSTMCritic(nn.Module):
  def __init__(self, state_dim, action_dim, h = 128):
    super().__init__()
    self.device = 'cpu'
    if torch.cuda.is_available(): self.device = torch.cuda.current_device()

    self.h_dim = h
    self.act_dim = action_dim

    """
    (&*&)
        utility embedding -> underperform
        cpu embedding -> very bad for the top layer
    """
    #self.Head = nn.Sequential(nn.Linear(num_agents_global+32+16 , 128),nn.ReLU())
    #self.utility_embedding = nn.Sequential(nn.Linear(num_agents_global, 32),nn.ReLU())
    #self.cpu_embedding = nn.Sequential(nn.Linear(nums_workers, 16), nn.ReLU())
#
    #self.V = nn.Sequential(nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, 32), nn.ReLU(),nn.Linear(32, 1))
    #self.A = nn.Sequential(nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, 32), nn.ReLU(),nn.Linear(32, action_dim))

    #self.utility_embedding = nn.Sequential(
    #    nn.Linear(num_agents_global, 32), 
    #    nn.ReLU(), 
    #    nn.Linear(32, 64), 
    #    nn.ReLU()
    #)
    #self.utility_embedding = nn.Sequential(nn.Linear(num_agents_global, 32), nn.ReLU(), nn.LayerNorm(32))
    #self.cpu_embedding = nn.Sequential(nn.Linear(nums_workers, 8), nn.ReLU(), nn.LayerNorm(8))
    self.num_agents_global = 20
    self.nums_workers = 10
    self.Head = nn.Sequential(nn.Linear(self.num_agents_global + self.num_agents_global+self.num_agents_global + self.nums_workers, 32), nn.ReLU())
    self.V = nn.Sequential( nn.Linear(32, 16), nn.ReLU(), nn.Linear(16, 1))
    self.A = nn.Sequential( nn.Linear(32, 16), nn.ReLU(), nn.Linear(16, action_dim))

    # Initialize parameter
    self.initialize_parameters()
    self.to(self.device)

  def initialize_parameters(self):
      for module in [self.Head, self.V, self.A]:
          for layer in module:
              if isinstance(layer, nn.Linear):
                  nn.init.kaiming_normal_(layer.weight, nonlinearity='relu')
                  nn.init.zeros_(layer.bias)

  def forward(self, obs, hc=None):
    b = type(hc)==int
    num_agents_global = 20
    nums_workers = 4

    obs = obs.squeeze(1)
    util = obs[:,num_agents_global:num_agents_global*2]#util embedding essential
    #FoV = obs[:,num_agents_global*2:num_agents_global*2+1]
    cpu_util = obs[:,-(nums_workers*2):-(nums_workers)]
    budget = obs[:,-(nums_workers):]
    x = torch.cat((obs[:,:num_agents_global],util , cpu_util,budget), dim=-1)
    x = self.Head(x)
    
    v = self.V(x)
    a = self.A(x)

    # re-center (apx) advantage
    a = a - a.mean(dim=-1, keepdim=True)

    q = v + a
    return q if b else (q, hc) # dim = action dim (i.e. it computes Q(S, A) for all A)

  def sample_action(self, obs, hc, epsilon, exploration):
    ''' episilon greedy, for all agents, the agent dimension is 0 in obs '''
    output, hc = self(obs, hc)
    best = output.argmax(-1).detach().squeeze()
    if not exploration: return best.tolist(), hc
    A = obs.size(0)
    mask = (torch.rand(A) < epsilon).long()
    a_s = [random.randint(0,self.act_dim-1) if mask[i] else best[i].item() for i in range(A)]
    return a_s, hc

    # rndm = torch.randint(self.act_dim, (A, ))
    # ac = mask * rndm + (1-mask) * best
    # return ac.tolist(), hc

  #def init_hidden_state(self, batch_size=1, training=False):
  #  if training is True:
  #    return torch.zeros([1, batch_size, self.h_dim]).to(self.device), torch.zeros([1, batch_size, self.h_dim]).to(self.device)
  #  else:
  #    return torch.zeros([1, 1, self.h_dim]).to(self.device), torch.zeros([1, 1, self.h_dim]).to(self.device)
  def init_hidden_state(self, batch_size=1, training=False):
    return None  # No LSTM, so no hidden state needed


class DuelingLSTMCritic_top_normal(nn.Module):
    def __init__(self, state_dim, action_dim, h=128):
        super().__init__()
        self.device = 'cpu'
        if torch.cuda.is_available(): self.device = torch.cuda.current_device()

        self.h_dim = h
        self.act_dim = 204 #need to be manually set when nums_workers is changed
        num_agents_global = 20
        self.headdim_input = num_agents_global*num_agents_global
        
        self.worker_cooperation_embedding = nn.Sequential(
            nn.Linear(state_dim, 64),  # From 16 to hidden dimension
            nn.ReLU(),
            nn.Linear(64, 64)  # Hidden to embedding size
        )

        self.Head = nn.Sequential(nn.Linear(128+20, 128), nn.ReLU())
        self.utility_embedding = nn.Sequential(
            nn.Linear(num_agents_global*num_agents_global, 128)
        ) #nn.Sequential(nn.Linear(self.headdim_input, 100), nn.ReLU())
        # nn with 20 succeed
        # nn with 256 fail
        # nn with 128-64 fail



        self.cpu_embedding  = nn.Sequential(
            nn.Linear(4, 10)
        )

        #self.cpu_embedding  = nn.Sequential(
        #    nn.Linear(nums_workers, 20)
        #)

        # Lower layer action embedding
        #self.action_embedding = nn.Sequential(
        #    nn.Linear(num_agents_global, 64)
        #)

        if False:
          self.cpu_actions_delay_bids_embedding = nn.Sequential(nn.Linear(num_agents_global, 50), nn.ReLU())
        else:
          self.cpu_actions_delay_bids_embedding = nn.Sequential(nn.Linear(num_agents_global, 50), nn.ReLU())

        #self.self_attention = nn.MultiheadAttention(embed_dim=h, num_heads=4, batch_first=True)

        ###self.V = nn.Sequential(nn.Linear(128, 64), nn.ReLU(),nn.Linear(64, 1))
        self.A = nn.Sequential(nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, self.act_dim))  ### change ###
        # Initialize parameters
        self.initialize_parameters()
        self.to(self.device)

    def initialize_parameters(self):
        # Custom initialization for linear layers
        for module in [self.Head,self.A, self.cpu_actions_delay_bids_embedding]:
            for layer in module:
                if isinstance(layer, nn.Linear):
                    init.xavier_normal_(layer.weight)
                    init.zeros_(layer.bias)

        # Initialize self-attention layer
        #if isinstance(self.self_attention, nn.MultiheadAttention):
        #    init.xavier_normal_(self.self_attention.in_proj_weight)
        #    init.zeros_(self.self_attention.in_proj_bias)
        #    init.xavier_normal_(self.self_attention.out_proj.weight)
        #    init.zeros_(self.self_attention.out_proj.bias)

    def forward(self, obs, hc=None):
        b = type(hc) == int

        utility = obs[...,:self.headdim_input]
        utility_output = self.utility_embedding(utility)
        cpu_output = self.cpu_embedding(obs[...,self.headdim_input:self.headdim_input+4])
        x = torch.cat((utility_output , cpu_output), dim=-1)
        x = self.Head(x)
          
        a = self.A(x)
        prob = torch.softmax(a, dim=-1)
        
        return prob if b else (prob, hc)  ### change ###


    def sample_high_action__(self, obs, hc, epsilon, exploration):
        '''Sample binary actions (0 or 1) based on output logits'''
        output, hc = self(obs, hc)
        logits = output.squeeze()
        if exploration and torch.rand(1).item() < epsilon:
            # Generate random binary actions
            actions = torch.randint(0, 16, logits.shape).float()
        else:
            probabilities = torch.sigmoid(logits)
            actions = torch.round(probabilities * 15).int()

            # Choose the action with the highest logit value
            #actions = (logits >= 0.5).float()
        # Ensure the output has size 16
        actions = actions.view(-1, self.act_dim)
        actions =actions.int().tolist()[0]
        try:
          actions = self.compact_to_matrix(actions)
        except Exception as e:
          a=1
        return actions.flatten().tolist(), hc
    
    def sample_high_action(self, obs, hc, epsilon, exploration):
        '''Sample binary actions (0 or 1) based on output logits'''
        #action_lower = obs.squeeze()[104:104+10]
        #x = np.zeros((10, 4), dtype=int)
        #for a in range(10):
        #    worker_idx = action_lower[a]
        #    if worker_idx != 4:
        #        x[a, int(worker_idx)] = 1
        output, hc = self(obs, hc)
        probs = output.squeeze()
        if exploration and torch.rand(1).item() < epsilon:
            # Generate random binary actions
            actions = torch.randint(0, self.act_dim, probs.shape[:-1]).float()
        else:
            # Choose the action with the highest logit value
            #actions = torch.round(torch.sigmoid(logits) * 11).float()#old
            actions = torch.multinomial(probs, 1)  ### change ###
        # Ensure the output has size 16
        #actions = self.action_amender(x, actions)
        actions = actions.view(-1, 1)
        return actions.int().tolist()[0], hc

    def action_amender(self, x, y):
        """
        Amend the action matrix y according to the rules:
        1. If x uses any worker (x[i][j] == 1 for any i), then y[j][j] = 1.
        2. If y[w][k] == 1 and no users utilize both worker w and worker k, set y[w][k] = 0.
        
        Args:
        x (torch.Tensor): A binary tensor of shape (10, 4) representing user-worker assignments.
        y (torch.Tensor): A binary tensor of shape (4, 4) representing worker-worker cooperation.

        Returns:
        torch.Tensor: Amended action matrix y of the same shape.
        """
        worker_shape = 4#x.shape[1]
        y = y.reshape(worker_shape, worker_shape)
        # Rule 1: Amend y[j][j] if any user uses worker j
        for worker in range(worker_shape):
            if x[:, worker].any():
                y[worker, worker] = 1
            else:
                y[worker, worker] = 0
        
        # Rule 2: Remove empty cooperation
        #for w in range(worker_shape):
        #    for k in range(worker_shape):
        #        if w != k and y[w, k] == 1 and not (x[:, w].any() and x[:, k].any()):
        #            y[w, k] = 0
        
        return y.flatten()

    def compact_to_matrix(self,compact):
      """
      Convert compact representation to 4x4 matrix.
      
      Parameters:
      compact (list of int): Compact representation, a list of 4 integers in the range [0, 15].

      Returns:
      np.ndarray: 4x4 matrix representing worker cooperation.
      """
      # Initialize a 4x4 matrix with zeros
      matrix = np.zeros((4, 4), dtype=int)
      
      for i, value in enumerate(compact):
          # Convert integer to 4-bit binary representation
          binary_rep = format(value, '04b')
          
          # Fill the corresponding row in the matrix
          matrix[i, :] = [int(bit) for bit in binary_rep]
      
      return matrix

    def init_hidden_state(self, batch_size=1, training=False):
        return None  # No LSTM, so no hidden state needed
  

class AdjacencyEmbedding(nn.Module):
    def __init__(self, num_agents_global, output_size=64, num_conv_layers=2):
        super(AdjacencyEmbedding, self).__init__()
        
        self.input_size = 20 * 20
        self.output_size = output_size
        
        # Initial channels for convolutional layers
        self.in_channels = 1
        self.out_channels = 32
        
        # Dynamically create convolutional layers
        self.convs = nn.ModuleList()
        for _ in range(num_conv_layers):
            self.convs.append(
                nn.Conv2d(self.in_channels, self.out_channels, kernel_size=3, stride=1, padding=1)
            )
            self.in_channels = self.out_channels  # Update for next layer
            
        # Compute the output size after convolutions for the fully connected layer
        flattened_size = self.input_size * self.out_channels
        
        # Fully connected layer to map to the desired output size
        self.adj_fc = nn.Linear(flattened_size, self.output_size)

    def forward(self, x):
        # Input: (batch_size, 1, num_agents_global, num_agents_global)
        for conv in self.convs:
            x = conv(x)  # Apply convolution
            x = torch.relu(x)  # Activation function
            
        # Flatten the output for the fully connected layer
        x = torch.flatten(x, start_dim=1)  # Flatten across all dimensions except batch
        x = self.adj_fc(x)  # Apply fully connected layer
        
        return x


   
class DuelingLSTMCritic_top(nn.Module):
    def __init__(self, state_dim, action_dim, h=128):
        super().__init__()
        self.device = 'cpu'
        if torch.cuda.is_available(): self.device = torch.cuda.current_device()

        self.h_dim = h
        self.act_dim = 15 #need to be manually set when nums_workers is changed
        self.headdim_input = num_workers_global*num_workers_global
        
        #self.Head = nn.Sequential(nn.Linear(64+16, 128), nn.ReLU())
        self.utility_embedding = nn.Sequential(
            nn.Linear( self.headdim_input, 64), nn.ReLU()
        ) 
        self.cpu_embedding = nn.Sequential(
            nn.Linear( 4, 32), nn.ReLU()
        ) 
        
        self.bids = nn.Sequential(
            nn.Linear( 4, 32), nn.ReLU()
        ) 
        #
        ## Advantage and value streams for Dueling DQN
        #self.A = nn.Sequential(nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, self.act_dim))
        #self.V = nn.Sequential(nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1))

        #self.utility_embedding = nn.Sequential(
        #    nn.Linear(self.headdim_input, 32), 
        #    nn.ReLU(), 
        #    nn.Linear(32, 64), 
        #    nn.ReLU()
        #)
        #self.cpu_embedding = nn.Sequential(
        #    nn.Linear(4, 32), nn.ReLU()
        #)
        if with_bids:
            self.bids_embedding = nn.Sequential(
                nn.Linear(4, 32), nn.ReLU()
            )

            
        if with_bids:
            self.Head = nn.Sequential(
                nn.Linear(64 + 32+32, 64), nn.ReLU()
            )
        else:
            self.Head = nn.Sequential(
                nn.Linear(64 + 32, 64), nn.ReLU()
            )

        self.A = nn.Sequential(
            nn.Linear(64, 32), nn.ReLU(),
            nn.Linear(32, self.act_dim)
        )
        self.V = nn.Sequential(
            nn.Linear(64, 32), nn.ReLU(),
            nn.Linear(32, 1)
        )

        self.initialize_parameters()
        self.to(self.device)

    def initialize_parameters(self):
        # Iterate over all modules
        for module in [self.Head, self.A, self.V]:
            for layer in module:
                if isinstance(layer, nn.Linear):
                    # Use Kaiming initialization for ReLU activations
                    nn.init.kaiming_normal_(layer.weight, nonlinearity='relu')
                    nn.init.zeros_(layer.bias)


    def forward(self, obs, hc=None):
        b = type(hc) == int

        utility = obs[...,:self.headdim_input]
        utility_output = self.utility_embedding(utility) 
        cpu_output = self.cpu_embedding(obs[...,self.headdim_input:self.headdim_input+num_workers_global]) 
        if with_bids:
            bids = self.bids_embedding(obs[...,self.headdim_input+num_workers_global:self.headdim_input+num_workers_global+num_workers_global]) 
            x = torch.cat((utility_output ,cpu_output, bids), dim=-1)
        else:
            x = torch.cat((utility_output , cpu_output), dim=-1)
        x = self.Head(x)
          
        v = self.V(x)
        a = self.A(x)
        # Re-center (approximate) advantage
        a = a - a.mean(dim=-1, keepdim=True)

        q = v + a
        return q if b else (q, hc)  # dim = action dim (i.e. it computes Q(S, A) for all A)

    def sample_high_action__(self, obs, hc, epsilon, exploration):
        '''Sample binary actions (0 or 1) based on output logits'''
        output, hc = self(obs, hc)
        logits = output.squeeze()
        if exploration and torch.rand(1).item() < epsilon:
            # Generate random binary actions
            actions = torch.randint(0, 16, logits.shape).float()
        else:
            probabilities = torch.sigmoid(logits)
            actions = torch.round(probabilities * 15).int()

            # Choose the action with the highest logit value
            #actions = (logits >= 0.5).float()
        # Ensure the output has size 16
        actions = actions.view(-1, self.act_dim)
        actions =actions.int().tolist()[0]
        try:
          actions = self.compact_to_matrix(actions)
        except Exception as e:
          a=1
        return actions.flatten().tolist(), hc
    
    def sample_high_action(self, obs, hc, epsilon, exploration):
        '''Sample binary actions (0 or 1) based on output logits'''
        #action_lower = obs.squeeze()[104:104+10]
        #x = np.zeros((10, 4), dtype=int)
        #for a in range(10):
        #    worker_idx = action_lower[a]
        #    if worker_idx != 4:
        #        x[a, int(worker_idx)] = 1
        output, hc = self(obs, hc)
        logits = output.squeeze()
        if exploration and torch.rand(1).item() < epsilon:
            # Generate random binary actions
            actions = torch.randint(0, self.act_dim, logits.shape[:-1]).float()
        else:
            # Choose the action with the highest logit value
            #actions = torch.round(torch.sigmoid(logits) * 11).float()#old
            actions = logits.argmax(-1).float() 
        # Ensure the output has size 16
        #actions = self.action_amender(x, actions)
        actions = actions.view(-1, 1)
        return actions.int().tolist()[0], hc

    def action_amender(self, x, y):
        """
        Amend the action matrix y according to the rules:
        1. If x uses any worker (x[i][j] == 1 for any i), then y[j][j] = 1.
        2. If y[w][k] == 1 and no users utilize both worker w and worker k, set y[w][k] = 0.
        
        Args:
        x (torch.Tensor): A binary tensor of shape (10, 4) representing user-worker assignments.
        y (torch.Tensor): A binary tensor of shape (4, 4) representing worker-worker cooperation.

        Returns:
        torch.Tensor: Amended action matrix y of the same shape.
        """
        worker_shape = 4#x.shape[1]
        y = y.reshape(worker_shape, worker_shape)
        # Rule 1: Amend y[j][j] if any user uses worker j
        for worker in range(worker_shape):
            if x[:, worker].any():
                y[worker, worker] = 1
            else:
                y[worker, worker] = 0
        
        # Rule 2: Remove empty cooperation
        #for w in range(worker_shape):
        #    for k in range(worker_shape):
        #        if w != k and y[w, k] == 1 and not (x[:, w].any() and x[:, k].any()):
        #            y[w, k] = 0
        
        return y.flatten()

    def compact_to_matrix(self,compact):
      """
      Convert compact representation to 4x4 matrix.
      
      Parameters:
      compact (list of int): Compact representation, a list of 4 integers in the range [0, 15].

      Returns:
      np.ndarray: 4x4 matrix representing worker cooperation.
      """
      # Initialize a 4x4 matrix with zeros
      matrix = np.zeros((4, 4), dtype=int)
      
      for i, value in enumerate(compact):
          # Convert integer to 4-bit binary representation
          binary_rep = format(value, '04b')
          
          # Fill the corresponding row in the matrix
          matrix[i, :] = [int(bit) for bit in binary_rep]
      
      return matrix

    def init_hidden_state(self, batch_size=1, training=False):
        return None  # No LSTM, so no hidden state needed
  
    

class SingleAgent:
  ''' Only used after training '''
  def __init__(self, critic, role):
    self.role, self.critic = role, critic
    self.reset()

  def act(self, obs):
    ''' obs: one axis '''
    o = torch.cat([self.role, torch.FloatTensor(obs).unsqueeze(0).unsqueeze(0).to(self.critic.device)], dim=-1)
    a, self.hcs = self.critic.sample_action(o, self.hcs, 0, False)
    return a

  # def update(self, done):
  #   ''' necessary to reset the hidden state '''
  #   if all(done): self.reset()

  def reset(self):
    self.hcs = self.critic.init_hidden_state(training=False)


class QMIXMixer_attention(nn.Module):
    def __init__(self, num_agents, state_dim, hidden_dim=211):
        super(QMIXMixer_attention, self).__init__()
        self.device = torch.cuda.current_device() if torch.cuda.is_available() else 'cpu'
        self.state_dim = state_dim
        self.num_agents = num_agents
        self.hidden_dim = hidden_dim

        self.proj_layer1 = nn.Linear(state_dim*num_agents, 128)
        #self.proj_layer2 = nn.Linear(256, 128)

        # Use a single linear layer for mixing weights
        self.mixing_layer = nn.Sequential(
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, 1)
        )

    def forward(self, state, individual_qs):
        self.to(self.device)
        x = F.relu(self.proj_layer1(state))
        #x = F.relu(self.proj_layer2(x))

        mixing_weights = torch.abs(self.mixing_layer(x))
        mixing_weights = F.softmax(mixing_weights, dim=-1)

        # Expand dimensions to prepare for element-wise multiplication
        individual_qs_expanded = individual_qs.unsqueeze(-1)  # shape: (batch_size, num_agents, 1)
        mixing_weights_expanded = mixing_weights.unsqueeze(-2)  # shape: (batch_size, 1, num_agents)

        # Element-wise multiplication
        joint_q = torch.sum(individual_qs_expanded * mixing_weights_expanded, dim=-1)
        
        return joint_q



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

        self.mixer = QMIXMixer_attention(self.n_agents, state_dim)
        self.high_dqn = DuelingLSTMCritic_top(high_state_dim, action_dim_high)

        # Separate optimizers for critic and high_dqn
        self.critic_optimizer = optim.Adam(self.critic.parameters(), lr=hyp.learning_rate_multi_agent)
        self.high_dqn_optimizer = optim.Adam(self.high_dqn.parameters(), lr=hyp.learning_rate_high_dqn)


        self.new_episode()

    def get_agents(self):
        agents = []
        for i in self.ag_ixs:
            c = DuelingLSTMCritic(self.critic_in, self.action_dim)
            c.load_state_dict(self.critic.state_dict())
            agents.append(SingleAgent(c, self.roles[i]))
        return agents

    def act(self, obs, exploration=True):
        obs = torch.FloatTensor(obs).unsqueeze(1)#.to(self.critic.device)
        o = torch.cat((self.roles[:, 0], obs), dim=-1)
        a, self.hcs = self.critic.sample_action(o, self.hcs, self.epsilon, exploration)
        return a

    def act_high(self, obs, exploration=True):
        obs = torch.FloatTensor(obs).unsqueeze(1)#.to(self.high_dqn.device)
        #o = torch.cat((self.roles[:, 0], obs), dim=-1)
        #obs = obs.unsqueeze(1)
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
        targets = (reward_total[:-1]) + self.hyp.gamma * q_target_max * dones

        o_ = torch.cat((self.batched_roles[:, :, :T], low_s), dim=-1)
        q_ = self.critic(o_.reshape(A * B, T, -1), A * B).reshape(A, B, T, -1).contiguous()
        q = q_.gather(-1, low_a_s)  ###.sum(0)

        o_s_qmix = low_s.reshape(B, T,-1)
        invidiual_q = q_.gather(-1, low_a_s).reshape(B, T,-1)
        joint_q = self.mixer(o_s_qmix,invidiual_q)
        joint_q = joint_q.view(A, B, T, 1)

        mix_loss = F.smooth_l1_loss(joint_q.sum(0), targets.sum(0))
        critic_loss = F.smooth_l1_loss(q.sum(0), targets.sum(0))
        total_loss = critic_loss + mix_loss

        self.critic_optimizer.zero_grad()
        total_loss.backward()
        self.critic_optimizer.step()

        # Code for DQN update
        self.dqn_update(high_s, high_a_s, reward_total, n_high_s, dones)


    def dqn_update(self, high_obs, high_actions, total_reward, next_obs, done_mask):
      A,B,T,_  = high_obs.shape
      # Remove all size-1 dimensions
      high_obs = high_obs.squeeze()  # [100, 118]
      high_actions = high_actions.squeeze()  # [100, 16]
      next_obs = next_obs.squeeze()  # [100, 118]

      # Compute Q-values for current states using top layer DQN
      q_values = self.high_dqn(high_obs)[0]  # [100, 16]

      # high_actions is an action representation of 16 elements
      # Assuming high_actions provides the indices of the selected actions
      high_actions = high_actions.argmax(dim=-1)  # Convert to [100] if high_actions is one-hot encoded

      # Gather Q-values for actions taken
      q_values = q_values.gather(1, high_actions.unsqueeze(1)).squeeze(1)  # [100]

      # Compute Q-values using top layer DQN for next observations
      with torch.no_grad():
          next_q_values = self.high_dqn(next_obs)[0]  # [100, 16]

      # Compute target Q-values
      total_reward = total_reward[10].view(A,B,T,-1).squeeze()  # [100]
      max_next_q_values = next_q_values.max(1)[0]  # [100]
      target_q_values = total_reward + self.hyp.gamma * max_next_q_values

      # Compute DQN loss
      dqn_loss = F.smooth_l1_loss(q_values, target_q_values)

      # Optimize DQN
      self.high_dqn_optimizer.zero_grad()
      dqn_loss.backward()
      self.high_dqn_optimizer.step()


    def dqn_update_olod(self, high_obs, high_actions, total_reward, next_obs, done_mask):
        next_obs = next_obs.squeeze(0)
        # Compute Q-values using top layer DQN
        with torch.no_grad():
            next_q_values = self.high_dqn(next_obs)

        #print("DQN update")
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
        A,B,T,_  = high_obs.shape

        high_obs = high_obs.squeeze(0)
        high_actions = high_actions.squeeze(0)
        # Compute Q-values for current states using top layer DQN
        q_values = self.high_dqn(high_obs)

        # Gather Q-values for actions taken #TODO: fix this high_actions reshaping
        q_values = q_values[0].gather(-1, high_actions)

        # Compute target Q-values
        total_reward = total_reward[10].view(A,B,T,-1) #total_reward.sum(dim=0, keepdim=True)
        #next_q_values = next_q_values[0].max(-1)[0].view(A, B, T, -1).detach()
        max_next_q_values = next_q_values[0].max(-1)[0].unsqueeze(-1)  # Max Q-value for each batch and time step
        target_q_values = total_reward + self.hyp.gamma * max_next_q_values
        # Compute DQN loss
        dqn_loss = F.smooth_l1_loss(q_values, target_q_values)

        # Optimize DQN
        self.optimiser.zero_grad()
        dqn_loss.backward()
        self.optimiser.step()
    