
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

