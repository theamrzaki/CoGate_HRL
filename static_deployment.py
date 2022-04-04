from os import listdir
from os.path import isfile, join
import random

from entities.user import user
from entities.worker    import worker
from entities.type    import Worker_Type,SolveMethod,Constraints
from assets    import services,static_evenly_distributed
from src.controller import simulation

num_users = 100
comm_range_static = 1000 #meter
comm_range_moving = 300 #meter
vel_thr = 5.0
moving_workers = True

Solve_Method = SolveMethod.OPTIMIZE
priorities = [2,1]
weights = {"alpha":1,"beta":1} #didn't affect the system 
constraints = [Constraints.range,Constraints.dir_vel,Constraints.deadline]
"""
DSRC 27 Mb/s https://www.hindawi.com/journals/jat/2017/2750452/
     of up to 300 meters
"""


directory = "input"
trajectories = [join(directory, f) for f in listdir(directory) if isfile(join(directory, f))]
id = 0
users = [] 
workers = []
for u in range(num_users):
    u_1 = user(id=id+1,upBW=20,downBW=15)
    u_1.set_service(services.Image)
    u_1.set_input_file(trajectories[u])
    users.append(u_1)

    #u_2 = user(id=id+2,upBW=20,downBW=15)
    #u_2.set_service(services.PointCloud)
    #u_2.set_input_file(trajectories[u])
    #users.append(u_2)
    #id+=2
    id+=1

    if moving_workers and u%2:
        w = worker(id=len(workers)+1,cpuFreq=12 ,ram=64,upBw=150,downBw=150,comm_range = comm_range_moving,Worker_Type_=Worker_Type.Moving)
        w.set_input_file(trajectories[u])
        workers.append(w)

workers.extend(static_evenly_distributed.add_workers_evenly_distributed(users,workers, CLOUDLET_COVERAGE = comm_range_static))

sim = simulation(
    users = users,
    workers = workers,
    minutes = 10,
    comm_range_static = comm_range_static,
    comm_range_moving = comm_range_moving,
    vel_thr = vel_thr,
    Solve_Method = Solve_Method,
    priorities = priorities,
    weights = weights,
    constraints = constraints,
    sim_name = Solve_Method.name + "-" +str([c.name for c in constraints]).replace(",","-"),
    batch = "A[1]",
    migrate = True
)
sim.run_simulation()
sim.print_stats()
sim.print_trajectories()
