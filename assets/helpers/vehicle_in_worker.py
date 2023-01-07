from entities.user import user

def vehicle_list_not_in_optimization(users_out_of_range:list[user],vehicle_list:list[int]):
    return_list = []
    users_out_of_range_ids = [u.id for u in users_out_of_range]
    for v in vehicle_list:
        if v.id not in users_out_of_range_ids:
            return_list.append(v)
    return len(return_list)
