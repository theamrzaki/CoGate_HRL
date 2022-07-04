from entities.user import user
from entities.worker import worker
from src.logger import logger



def run_first_step_offloading(users:list[user],workers:list[worker],selected_workers:dict,log:logger):
    for u in selected_workers.keys():
        if selected_workers[u] != -1:
            # first offloading 
            if u.worker_associated == -1:
                u.worker_associated = selected_workers[u]
                u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
                workers[selected_workers[u]].add_vehicle(u)
            # migration occurs
            elif log.sim.migrate:
                if u in selected_workers.keys():#exceeded comm range
                    if u.worker_associated != selected_workers[u]: 
                        workers[u.worker_associated].remove_vehicle(u)
                        u.worker_associated = selected_workers[u]
                        u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
                        workers[selected_workers[u]].add_vehicle(u)
            # no migration occurs
            else:
                pass
            
        else:
            u.worker_associated = -1




def run_migration_if_needed(users:list[user],workers:list[worker],selected_workers:dict,log:logger):
    for u in selected_workers.keys():
        if selected_workers[u] != -1:
            # first offloading 
            if u.worker_associated == -1:
                u.worker_associated = selected_workers[u]
                u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
                workers[selected_workers[u]].add_vehicle(u)
                log.migration(u,selected_workers[u],"offloading")
            # migration occurs
            elif log.sim.migrate:
                if u in selected_workers.keys():#exceeded comm range
                    if u.worker_associated != selected_workers[u]: 
                        workers[u.worker_associated].remove_vehicle(u)
                        u.worker_associated = selected_workers[u]
                        u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
                        u.add_migration()
                        workers[selected_workers[u]].add_vehicle(u)
                        log.migration(u,selected_workers[u],"migration")
            # no migration occurs
            else:
                pass
            
        else:
            """
                when exceeding system resources, 
                and no worker can be found to satisfy
                the user's constraints 
                (optimization returns 0 for p_uw)
            """
            u.add_worker_not_found()
            u.add_exceed_deadline()
            u.worker_associated = -1
            log.worker_not_found(u)

