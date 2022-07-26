

from collections import Counter
import numpy as np
import matplotlib.pyplot as plt

one_tier   = Counter({0: 16674, 1: 7695, 2: 1009, 3: 622, 5: 279, 7: 253, 4: 229, 6: 80, 8: 57, 13: 40, 12: 30, 11: 20, 9: 9, 10: 3})
multi_tier = Counter({0: 14398, 1: 7992, 2: 1751, 3: 1227, 4: 602, 5: 521, 7: 259, 6: 87, 8: 53, 13: 43, 12: 35, 11: 22, 9: 6, 10: 4})

labels, values = zip(*one_tier.items())
indexes = np.arange(len(labels))
width = 1

labels2, values2 = zip(*multi_tier.items())
indexes2 = np.arange(len(labels))
width = 1

plt.bar(indexes, values, width)
plt.bar(indexes2, values2, width, alpha = 0.5)
plt.xticks(indexes + width * 0.5, labels)
plt.show()