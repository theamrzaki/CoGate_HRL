import scipy.stats as ss
import numpy as np
import matplotlib.pyplot as plt
import os
"""
https://stackoverflow.com/questions/37411633/how-to-generate-a-random-normal-distribution-of-integers
"""
def create_random_folder(path):
    
    with open(path,"w") as f:
        x = np.arange(0, 10)
        #xU, xL = x + 0.5, x - 0.5 
        #prob = ss.norm.cdf(xU, scale = 3) - ss.norm.cdf(xL, scale = 3)
        #prob = prob / prob.sum() # normalize the probabilities so their sum is 1
        nums = np.random.choice(x, size = 300, p = [0.1 for a in x]) #all with same prob
        for n in nums:
            f.write("%s\n" % n)
        return nums

def read_random_file(path):
    with open(path, "r") as f:
        output = [int(l) for l in f.readlines()]
    return output



command = "python3.9 /home/zaki/Desktop/Projects/PlatoonMigrate/static_deployment.py"

experiment_name = "3Dec-20user-4workers-0.4-2e8"
inner_size = 300
def create_random_files(exp):
    experiment_name = "random_files/"+exp
    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate"  + "/sims/"+ experiment_name + "/"
    os.makedirs(folder_path, exist_ok=True)
    create_random_folder(folder_path + "_Random_integers_1_10.txt")

for i in range(100,100+inner_size+1):
    print("---------------" "[A_" + str(i)+"]""---------------")
    create_random_files("[A_" + str(i)+"]")
