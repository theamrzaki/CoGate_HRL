import numpy as np
from collections import Counter
from builtins import min as builtin_min

def fix_repeated_once(elements):
    element_counts = Counter(elements)
    
    # Check if all elements are distinct
    if all(count == 1 for count in element_counts.values()):
        # Find the second minimum element
        second_min_element = builtin_min(ele for ele in elements if ele != builtin_min(elements))
        
        # Replace each element that appears only once with the second minimum element
        elements = [second_min_element if count == 1 else ele for ele, count in element_counts.items()]
        
        return elements
    
    while any(count == 1 for count in element_counts.values()):
        # Find the element repeated once
        element_repeated_once = next((key for key, value in element_counts.items() if value == 1 and key != -1), None)
        
        # Find the second minimum repetition element that is not -1
        eligible_elements = [key for key, value in element_counts.items() if key != -1 and value > 1]
        second_min_element = builtin_min(eligible_elements, default=None)
        
        # Check if both elements were found
        if element_repeated_once is not None and second_min_element is not None:
            # Fix the element repeated once to be with the second minimum repetition element
            elements = [second_min_element if ele == element_repeated_once else ele for ele in elements]
            
            # Update the counts
            element_counts = Counter(elements)
        else:
            # Break the loop if no more fixes can be made
            break
    
    return elements

def fix_single(arr):
    count_dict = {}
    arr = arr.tolist()
    # Count the occurrences of each element
    for num in arr:
        if num in count_dict:
            count_dict[num] += 1
        else:
            count_dict[num] = 1
    
    # Mark the elements repeated once as -1
    for num, count in count_dict.items():
        if count < 2:  # If repeated once
            arr[arr.index(num)] = -1
    
    return arr

def get_min(list):
  current_min = list[0] 
  current_min_index = 0 
  i = 0
  for num in list:       
    if num < current_min:
      current_min = num  
      current_min_index = i 
    i += 1
  return current_min , current_min_index

def sum(list):
  sum_ = 0
  for num in list:       
    sum_ += num
  return sum_

def sort_multiple_params_desc(list:list,sorter_param_order = 1):
  """
    list = [
      (100,3),
      (200,5),
      (200,8),
      (500,6)
    ]
    result = '[(500, 6), (200, 8), (200, 5), (100, 3)]'
  """
  if sorter_param_order == 1: #sort acording to first param
    result = sorted(list, key = lambda x: (x[0], x[1]), reverse=True)
  elif sorter_param_order == 2: #sort acording to second param
    result = sorted(list, key = lambda x: (x[1], x[0]), reverse=True)
  return result


def sort_multiple_params_desc_with_external_order(list:list,sorter_param_order = 1):
  """
    list = [
      (100,3),
      (200,5),
      (200,8),
      (500,6)
    ]
    result = '[(500, 6), (200, 8), (200, 5), (100, 3)]'
  """
  if sorter_param_order == 1: #sort acording to first param
    result = sorted(list, key = lambda x: (x[0], x[1]), reverse=True)
  elif sorter_param_order == 2: #sort acording to second param
    result = sorted(list, key = lambda x: (x[1], x[0]), reverse=True)
  return result

def sort_multiple_params_asc_with_external_order(list:list,sorter_param_order = 1):
  """
    list = [
      (100,3),
      (200,5),
      (200,8),
      (500,6)
    ]
    result = '[(500, 6), (200, 8), (200, 5), (100, 3)]'
  """
  if sorter_param_order == 1: #sort acording to first param
    result = sorted(list, key = lambda x: (x[0], x[1]), reverse=False)
  elif sorter_param_order == 2: #sort acording to second param
    result = sorted(list, key = lambda x: (x[1], x[0]), reverse=False)
  return result

def sort_dict_by_value(inout:dict):
  """
  https://stackoverflow.com/a/2258273
  """
  sorted_list = sorted(inout.items(), key=lambda x: x[1])
  return sorted_list




def sort_desc(list:list):
  result = sorted(list,reverse=True)
  return result



def sort_list_by_dict(list:list,dict:dict):
  #https://stackoverflow.com/a/12987229
  result = sorted(list, key=dict.get,reverse=True)
  return result

def get_avg(list):
  if len(list)>=1:
    return sum(list) / len(list)
  else:
    return 0.0

def get_avg_ifzero_become_1(list):
    avg = 0
    if len(list)>=1:
      avg = sum(list) / len(list)
    else:
      avg = sum(list)
    if avg == 0:
      return 1
    else:
      return avg

def get_percentiles(list):
  p_25 = 0#np.percentile(list,25)
  p_50 = 0#np.percentile(list,50)
  p_75 = 0#np.percentile(list,75)
  p_95 = 0#np.percentile(list,95)
  return str(p_25) + "/" +str(p_50) + "/" +str(p_75) + "/" +str(p_95) 

def get_avg_no_neg_one(list):
  list = [i for i in list if i != -1]
  if len(list)>=1:
    return sum(list) / len(list)
  else:
    return 0.0
  
  
def get_coverage_score(coverage_percentages):
    coverage_percentages = [i for i in coverage_percentages if i != -1]
    T = len(coverage_percentages)
    
    if T >= 1:
        max_coverage_per_time_step = 100
        cumulative_coverage = sum(coverage_percentages)
        coverage_score = cumulative_coverage / (max_coverage_per_time_step * T)
        return coverage_score
    else:
        return 0.0
  
def get_avg_with_no_zero(list):
  list = [i for i in list if i != 0]
  if len(list)>=1:
    return sum(list) / len(list)
  else:
    return 0.0

def get_sum(list):
  list = sum(list)
  return list

def get_avg_with_no_zero_no_neg_one(list):
  list = [i for i in list if i != 0]
  list = [i for i in list if i != -1]
  if len(list)>1:
    return sum(list) / len(list)
  else:
    return 0.0

def flatten(list_of_lists):
  #https://stackabuse.com/python-how-to-flatten-list-of-lists/
  flat_list = [item for sublist in list_of_lists for item in sublist]
  return flat_list

def count_repeations(list):
  counted_list = {i:list.count(i) for i in list}
  return counted_list

#https://stackoverflow.com/a/929107
"""
With no norm --> would be same as with no-quality
with inc max --> more similar to no-quality
best was found 
  -new_min = -2
  -new_max = 10 or 5
"""
def range_converter(Value, OldMax=100, OldMin=20, NewMax=10, NewMin = -1):
  OldRange = (OldMax - OldMin)  
  NewRange = (NewMax - NewMin)  
  NewValue = (((Value - OldMin) * NewRange) / OldRange) + NewMin
  if NewValue == 0:
    NewValue = 1
  return NewValue

#print(range_converter(10))#--> 1 (cold start) in controller.py & migration.py 
#print(range_converter(7.5))#--> -1constraint 

def range_converter_rssi(Value, OldMax=-40, OldMin=-100, NewMax=10, NewMin = -5):
  OldRange = (OldMax - OldMin)  
  NewRange = (NewMax - NewMin)  
  NewValue = (((Value - OldMin) * NewRange) / OldRange) + NewMin
  if NewValue == 0:
    NewValue = 1
  return NewValue

#print(range_converter_rssi(-100)) #for 120 --> -5
#print(range_converter_rssi(-40)) #for 60 --> 10
#print(range_converter_rssi(-84)) 

import random
def get_comp_caps(desired_mean,seed):
    random.seed(seed)
    # Define the range of computation capacities in GHz
    min_capacity = 1
    max_capacity = 4
    allowed_capacities = [1,2,3,4]
    # Number of workers
    num_workers =8 
    
    # Create a list of random integers within the specified range
    computation_capacities = [random.choice(allowed_capacities) for _ in range(num_workers)]
    
    # Calculate the current mean of the list
    current_mean = sum(computation_capacities) / num_workers
    
    # Adjust the values to achieve the desired mean
    adjustment = round(desired_mean - current_mean)
    
    # Ensure capacities don't fall below min_capacity or exceed max_capacity
    computation_capacities = [
        min(max_capacity, max(min_capacity, int(round(capacity + adjustment))) )
        for capacity in computation_capacities
    ]
    return computation_capacities
    #random.seed(seed)
    #comp_list = []
    #if desired_mean ==1:
    #  comp_list = [1,1,1,1]
    #elif desired_mean ==2:
    #  comp_list = [1,1,1,5]
    #elif desired_mean ==3:
    #  comp_list = [1,1,5,5]
    #elif desired_mean ==4:
    #  comp_list = [1,5,5,5]
    #elif desired_mean ==5:
    #  comp_list = [5,5,5,5]
    #random.shuffle(comp_list)
    #return comp_list
