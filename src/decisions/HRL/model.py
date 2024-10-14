from torch.utils.tensorboard import SummaryWriter
import torch
import collections
import random, numpy as np, torch
nn = torch.nn
F = torch.nn.functional
optim = torch.optim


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
    def __init__(self, state_dim, action_dim, h=256):
        super().__init__()
        self.device = 'cpu'
        if torch.cuda.is_available(): 
            self.device = torch.cuda.current_device()

        self.h_dim = h
        self.act_dim = action_dim

        self.Head = nn.Sequential(nn.Linear(10 + 100+100, h), nn.ReLU())
        self.utility_embedding = nn.Sequential(nn.Linear(10, 50), nn.ReLU(),nn.Linear(50, 100))
        self.cpu_embedding = nn.Sequential(nn.Linear(4, 100), nn.ReLU())

        self.V = nn.Sequential(nn.Linear(h, 64), nn.ReLU(), nn.Linear(64, 1))
        self.A = nn.Sequential(nn.Linear(h, 64), nn.ReLU(), nn.Linear(64, action_dim))

        self.initialize_parameters()
        self.to(self.device)

    def initialize_parameters(self):
        for module in [self.Head, self.V, self.A]:
            for layer in module:
                if isinstance(layer, nn.Linear):
                    init.xavier_normal_(layer.weight)
                    init.zeros_(layer.bias)

    def forward(self, obs, hc=None):
        obs = obs.squeeze(1)
        try:
            util = obs[:, 20:40]#self.utility_embedding(obs[:, 20:40])
            cpu_util = self.cpu_embedding(obs[:, -6:])
            x = torch.cat(( obs[:, :20],util,cpu_util), dim=-1)
        except Exception as e:
            a = 1
        x = self.Head(x)
        v = self.V(x)
        a = self.A(x)
        a = a - a.mean(dim=-1, keepdim=True)
        q = v + a
        return q if isinstance(hc, int) else (q, hc)

    def sample_action(self, obs, hc, epsilon, exploration):
        output, hc = self(obs, hc)
        best = output.argmax(-1).detach().squeeze()
        if not exploration: 
            return best.tolist(), hc
        A = obs.size(0)
        mask = (torch.rand(A) < epsilon).long()
        a_s = [random.randint(0, self.act_dim - 1) if mask[i] else best[i].item() for i in range(A)]
        return a_s, hc

    def init_hidden_state(self, batch_size=1, training=False):
        return None  # No LSTM, so no hidden state needed

class DuelingLSTMCritic_top__OLD(nn.Module):
    def __init__(self, state_dim, action_dim, h=10):
        super().__init__()
        self.device = 'cpu'
        if torch.cuda.is_available(): self.device = torch.cuda.current_device()

        self.h_dim = h
        self.act_dim = action_dim

        self.Head = nn.Sequential(nn.Linear(state_dim, h), nn.ReLU())

        self.utility_embedding = nn.Sequential(nn.Linear(100, 10), nn.ReLU())

        #self.self_attention = nn.MultiheadAttention(embed_dim=h, num_heads=4, batch_first=True)

        self.V = nn.Sequential(nn.Linear(h, h), nn.ReLU(), nn.Linear(h, 1))
        self.A = nn.Sequential(nn.Linear(h, h), nn.ReLU(), nn.Linear(h, self.act_dim))
        # Initialize parameters
        self.initialize_parameters()
        self.to(self.device)

    def initialize_parameters(self):
        # Custom initialization for linear layers
        for module in [self.Head, self.V, self.A, self.utility_embedding]:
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
        # Check if the input includes the batch dimension or not
        #if obs.dim() == 3:
        #    utility_obs = obs[:,:, :100]  # Select the first 100 elements from the last dimension
        #elif obs.dim() == 4:
        #    utility_obs = obs[:, :, :, :100]  # Select the first 100 elements from the last dimension
 #
        ## Embed the first 100 elements of the state
        #embedded_vector = self.utility_embedding(utility_obs.to(self.device))
#
        #if obs.dim() == 3:
        #    # Concatenate the embedded vector with the remaining state
        #    x = torch.cat((embedded_vector, obs[:,:, 100:].to(self.device)), dim=2)
        #elif obs.dim() == 4:
        #    # Concatenate the embedded vector with the remaining state
        #    x = torch.cat((embedded_vector, obs[:,:,:, 100:].to(self.device)), dim=3)
        
        try:
          # Pass the concatenated vector through the Head layer
          x = self.Head(obs)

          # Add a batch dimension for the self-attention layer
          # Transpose the input for the self-attention layer

          # Add a batch dimension for the self-attention layer and transpose
          #x = x.unsqueeze(1)  # Add sequence length dimension
          #x, _ = self.self_attention(x, x, x)
          #x = x.squeeze(1)  # Remove sequence length dimension

          v = self.V(x)
          a = self.A(x)
          # Re-center (approximate) advantage
          a = a - a.mean(dim=-1, keepdim=True)

          q = v + a
        except Exception as e:
          a=1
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
            actions = torch.randint(0, 11, logits.shape[:-1]).float()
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
    
class GCNLayer(nn.Module):

    """

    A simple GCN layer that takes an adjacency matrix and input features.

    """

    def __init__(self, input_dim, output_dim):

        super(GCNLayer, self).__init__()

        self.weights = nn.Parameter(torch.rand(input_dim, output_dim))

        self.bias = nn.Parameter(torch.zeros(output_dim))



    def forward(self, adjacency_matrix, features):

        # Ensure adjacency_matrix and features are tensors

        if isinstance(adjacency_matrix, np.ndarray):

            adjacency_matrix = torch.tensor(adjacency_matrix, dtype=torch.float32)

        if isinstance(features, np.ndarray):

            features = torch.tensor(features, dtype=torch.float32)

        # Move adjacency_matrix and features to the same device as the model's weights

        adjacency_matrix = adjacency_matrix.to(self.weights.device)

        features = features.to(self.weights.device)



        adjacency_matrix = adjacency_matrix.view(-1, 20, 20)

        batch_size = adjacency_matrix.shape[0]

        if len(features.shape) == 2:  # If features are flat

          features = features.view(batch_size, 20, -1)  # Reshape to [batch_size, 20, input_dim]

        # Implementing GCN layer operation: A * X * W

        # where A is the adjacency matrix, X is the feature matrix, and W is the weight matrix.

        support = torch.matmul(features, self.weights)

        output = torch.matmul(adjacency_matrix, support)

        return output + self.bias  # Adding bias for each node

class DuelingLSTMCritic_top(nn.Module):
    def __init__(self, state_dim, action_dim, h=122):
        super().__init__()
        self.device = 'cpu'
        if torch.cuda.is_available(): self.device = torch.cuda.current_device()

        self.h_dim = h
        self.act_dim = 11
        
        self.Head = nn.Sequential(nn.Linear(50+256, h), nn.ReLU())
        self.utility_embedding = nn.Sequential(nn.Linear(100, 50), nn.ReLU())
        self.cpu_embedding = nn.Sequential(nn.Linear(18, 256), nn.ReLU())
        self.cpu_actions_delay_bids_embedding = nn.Sequential(nn.Linear(18, 256), nn.ReLU())
        #self.self_attention = nn.MultiheadAttention(embed_dim=h, num_heads=4, batch_first=True)

        self.V = nn.Sequential(nn.Linear(h, h), nn.ReLU(), nn.Linear(h, 1))
        self.A = nn.Sequential(nn.Linear(h, h), nn.ReLU(), nn.Linear(h, self.act_dim))
        # Initialize parameters
        self.initialize_parameters()
        self.to(self.device)

    def initialize_parameters(self):
        # Custom initialization for linear layers
        for module in [self.Head, self.V, self.A, self.cpu_actions_delay_embedding]:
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

        
        try:
          # Check if the input includes the batch dimension or not
          #if obs.dim() == 3:
          #  utility_obs = obs[:,:, :100]  # Select the first 100 elements from the last dimension
          #elif obs.dim() == 2:
          #    utility_obs = obs[:, :100]  # Select the first 100 elements from the last dimension
  ##
          ### Embed the first 100 elements of the state
          #embedded_vector = self.utility_embedding(utility_obs.to(self.device))
  ##
          #if obs.dim() == 3:
          #    # Concatenate the embedded vector with the remaining state
          #  x = torch.cat((embedded_vector, obs[:,:, 100:].to(self.device)), dim=2)
          #elif obs.dim() == 2:
          ##    # Concatenate the embedded vector with the remaining state
          #    x = torch.cat((embedded_vector, obs[:, 100:].to(self.device)), dim=1)
          # Pass the concatenated vector through the Head layer
          utility = obs[...,:400]
          utility_output =self.utility_embedding(utility)
          cpu_output = self.cpu_embedding(obs[...,400:400+6])
          cpu_actions_delay_output = self.cpu_actions_delay_bids_embedding(obs[...,400+6:])
          x = torch.cat((utility_output,cpu_output, cpu_actions_delay_output), dim=-1)
          x = self.Head(x)

          # Add a batch dimension for the self-attention layer
          # Transpose the input for the self-attention layer

          # Add a batch dimension for the self-attention layer and transpose
          #x = x.unsqueeze(1)  # Add sequence length dimension
          #x, _ = self.self_attention(x, x, x)
          #x = x.squeeze(1)  # Remove sequence length dimension

          v = self.V(x)
          a = self.A(x)
          # Re-center (approximate) advantage
          a = a - a.mean(dim=-1, keepdim=True)

          q = v + a
        except Exception as e:
          print("error top layer:",e)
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
            actions = torch.randint(0, 11, logits.shape[:-1]).float()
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
    