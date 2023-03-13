import scipy.stats as ss
import numpy as np
import matplotlib.pyplot as plt

"""
https://stackoverflow.com/questions/37411633/how-to-generate-a-random-normal-distribution-of-integers
"""
def create_random_folder(path):
    with open(path,"w") as f:
        x = np.arange(0, 10)
        #xU, xL = x + 0.5, x - 0.5 
        #prob = ss.norm.cdf(xU, scale = 3) - ss.norm.cdf(xL, scale = 3)
        #prob = prob / prob.sum() # normalize the probabilities so their sum is 1
        nums = np.random.choice(x, size = 50, p = [0.1 for a in x]) #all with same prob
        for n in nums:
            f.write("%s\n" % n)
        return nums

def read_random_file(path):
    with open(path, "r") as f:
        output = [int(l) for l in f.readlines()]
    return output

create_random_folder("a")