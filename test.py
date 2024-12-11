import itertools
from more_itertools import set_partitions
nums_workers = 4
workers = ["w"+str(i+1) for i in range(nums_workers)]
combinations_list = list(set_partitions(workers))

print(combinations_list[14])

