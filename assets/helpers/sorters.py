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

def get_avg(list):
  if len(list)>1:
    return sum(list) / len(list)
  else:
    return 0.0