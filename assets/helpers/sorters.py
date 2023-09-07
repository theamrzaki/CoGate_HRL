import numpy as np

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

def get_avg_with_no_zero(list):
  list = [i for i in list if i != 0]
  if len(list)>=1:
    return sum(list) / len(list)
  else:
    return 0.0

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