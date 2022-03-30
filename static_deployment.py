from pickle import TRUE
import matplotlib.pyplot as plt
from os import listdir
from os.path import isfile, join

from numpy import True_

from entities.user import user
from entities.worker    import worker
from assets    import services
from assets    import static_evenly_distributed
from src.controller import simulation

directory = "input"
trajectories = [join(directory, f) for f in listdir(directory) if isfile(join(directory, f))]
num_users = 40
comm_range = 300 #meter
"""
DSRC 27 Mb/s https://www.hindawi.com/journals/jat/2017/2750452/
     of up to 300 meters
"""


id = 0
users = [] 
for u in range(num_users):
    u_1 = user(id=id+1,upBW=27,downBW=15)
    u_1.set_service(services.Image)
    u_1.set_input_file(trajectories[u])
    users.append(u_1)

    u_2 = user(id=id+2,upBW=27,downBW=15)
    u_2.set_service(services.PointCloud)
    u_2.set_input_file(trajectories[u])
    users.append(u_2)
    id+=2

workers = static_evenly_distributed.add_workers_evenly_distributed(MAX_X_Y = 16000, CLOUDLET_COVERAGE = comm_range)


sim = simulation(
    users = users,
    workers = workers,
    minutes = 10,
    comm_range = comm_range,
    sim_name = "NO-mig",
    batch = "A[1]",
    migrate = False
)
sim.run_simulation()
sim.print_stats()
