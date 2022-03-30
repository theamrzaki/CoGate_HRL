from entities.user import user
from entities.worker import worker
from entities import type



def check_direction(u:user,w:worker,selected_w:int):
    """
        if 
            moving && same_dir --> migrate

            moving && diff_dir --> stay
        else
            not_moving --> migrate
    """
    if w.Worker_Type == type.Worker_Type.Moving:
        if  (w.time_step < len(u.dir_list))  and (w.time_step < len(w.dir_list)) and \
            (u.dir_list[w.time_step] == w.dir_list[w.time_step]):
            return selected_w
        else: #different direction --> no migration, stay as it is 
            return u.worker_associated

    elif w.Worker_Type == type.Worker_Type.static:
        return selected_w



def check_relative_vel(u:user,w:worker,selected_w:int,thr:float):
    """
        if 
            moving && within_thr --> migrate

            moving && not_within_thr --> stay
        else
            not_moving --> migrate
    """
    if w.Worker_Type == type.Worker_Type.Moving:
        if  (w.time_step < len(u.speed_list))  and (w.time_step < len(w.speed_list)) and \
            (abs(u.speed_list[w.time_step] - w.speed_list[w.time_step])<thr):
            return selected_w
        else: #not_within_thr --> no migration, stay as it is 
            return u.worker_associated

    elif w.Worker_Type == type.Worker_Type.static:
        return selected_w