from math import ceil, floor


a_list = list(range(120))
limit = 60
result = []

increment_c = ceil(len(a_list)/limit)
increment_f = floor(len(a_list)/limit)
count = 0
i=0
while i < len(a_list):
    result.append(a_list[i])
    if count%2 == 0:
        i += 1
    elif count%2 == 1:
        i += 2
    elif count%3 == 1:
        i += 2
    count +=1
print(result)
print(len(result))
"""

import random
random.seed(10)
aList = list(range(120))
sampled_list = random.sample(aList, 10)
print(sampled_list)
print()
random.seed(10)
sampled_list = random.sample(aList, 20)
print(sampled_list)
print()

"""