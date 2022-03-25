from entities.user import user
from entities.worker import worker
from src.logger import logger

def run_migration_if_needed(users:list[user],workers:list[worker],selected_workers:list[int],log:logger):
    for i,selected_w in enumerate(selected_workers):
        # first offloading 
        if users[i].worker_associated == -1:
            users[i].worker_associated = selected_w
            users[i].visited_nodes.append((log.sim.simulation_sec,selected_w))
            log.migration(users[i],selected_w,"first_offloading")
        # migration occurs
        elif users[i].worker_associated != selected_w and log.sim.migrate:
            users[i].worker_associated = selected_w
            users[i].visited_nodes.append((log.sim.simulation_sec,selected_w))
            users[i].add_migration()
            log.migration(users[i],selected_w,"migration")
        # no migration occurs
        else:
            pass
        
