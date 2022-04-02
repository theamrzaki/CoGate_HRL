from entities.user import user
from entities.worker import worker
from src.logger import logger

def run_migration_if_needed(users:list[user],workers:list[worker],selected_workers:dict,log:logger):
    for u in users:
        # first offloading 
        if u.worker_associated == -1:
            u.worker_associated = selected_workers[u]
            u.visited_nodes.append((log.sim.simulation_sec,selected_workers[u],workers[selected_workers[u]].Worker_Type.name))
            workers[selected_workers[u]].add_vehicle(u)
            log.migration(u,selected_workers[u],"first_offloading")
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
        
