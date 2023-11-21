import torch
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

