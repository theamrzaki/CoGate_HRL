from os import listdir
from os.path import isfile, join
import random
import argparse

from entities.user import user
from entities.worker    import worker
from entities.type    import Worker_Type,SolveMethod,Constraints
from assets    import services,static_evenly_distributed
from src.controller import simulation

num_users = 100
comm_range_static = 1000 #meter
comm_range_moving = 100 #meter
vel_thr = 5.0
moving_workers = True
batch = "[A_1]"

Solve_Method = SolveMethod.OPTIMIZE
priorities = [2,1]
weights = {"alpha":1,"beta":1} #didn't affect the system 
constraints = [Constraints.range,Constraints.dir_vel,Constraints.deadline]

arguments= True
#region arguments
if arguments:
    parser = argparse.ArgumentParser(description='Description of your program')
    parser.add_argument('--users', help='Number of Users', required=True)
    parser.add_argument('--batch', help='batch NAME', required=True)
    args = vars(parser.parse_args())
    num_users = int(args["users"])
    batch = args["batch"]
#endregion

"""
DSRC 27 Mb/s https://www.hindawi.com/journals/jat/2017/2750452/
     of up to 300 meters
"""





directory = "assets/paths/luxembourg"
trajectories = [join(directory, f) for f in listdir(directory) if isfile(join(directory, f))]
id = 0
users = [] 
workers = []
i = 0
cpuFreq_limit = [12,13]
#for u in range(num_users):
while True:
    
    u_1 = user(id=id,upBW=random.randint(20,25),downBW=15)
    u_1.set_service(services.Image)
    u_1.set_input_file(trajectories[i])
    users.append(u_1)

    #u_2 = user(id=id+2,upBW=20,downBW=15)
    #u_2.set_service(services.PointCloud)
    #u_2.set_input_file(trajectories[u])
    #users.append(u_2)
    #id+=2
    id+=1
    
    if moving_workers:
        for inner_i in range(1,4):
            w = worker(id=len(workers)+1,cpuFreq=random.randint(12,17) ,ram=64,upBw=150,downBw=150,comm_range = comm_range_moving,Worker_Type_=Worker_Type.Moving)
            w.set_input_file(trajectories[i+inner_i])
            workers.append(w)
    i+=4

    if id == num_users:
        break

workers.extend(static_evenly_distributed.add_workers_evenly_distributed(users,workers, CLOUDLET_COVERAGE = comm_range_static))

sim = simulation(
    users = users,
    workers = workers,
    minutes = 5,
    comm_range_static = comm_range_static,
    comm_range_moving = comm_range_moving,
    vel_thr = vel_thr,
    Solve_Method = Solve_Method,
    priorities = priorities,
    weights = weights,
    constraints = constraints,
    sim_name = Solve_Method.name + "_" +str([c.name for c in constraints]).replace(",","_"),
    batch = batch,
    migrate = True
)
sim.run_simulation()
sim.print_stats()
#sim.print_trajectories()
