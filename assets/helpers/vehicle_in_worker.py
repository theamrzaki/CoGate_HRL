from entities.user import user

def vehicle_list_not_in_optimization(users_out_of_range:list[user],vehicle_list:list[int]):
    return_list = []
    for v in vehicle_list:
        if v not in users_out_of_range:
            return_list.append(v)
    return len(return_list)
