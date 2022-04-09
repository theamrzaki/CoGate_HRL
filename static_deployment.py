
import argparse

from entities.type    import SolveMethod,Constraints
from src.controller import simulation

num_users = 50
comm_range_static = 1000 #meter #range of RSU
comm_range_moving = 300 #meter  #precpetion range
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
    parser.add_argument('--users',default=50, help='Number of Users', required=True)
    parser.add_argument('--batch',default="[A_1]", help='batch NAME', required=True)
    args = vars(parser.parse_args())
    num_users = int(args["users"])
    batch = args["batch"]
#endregion




trajectories = "/home/zaki/Desktop/Projects/PlatoonMigrate" + "/assets/paths/luxembourg"
cpuFreq_limit = [12,13]
upBW_limit = [20,25]

sim = simulation(
    trajectories = trajectories,
    moving_workers = moving_workers,
    num_users = num_users,
    cpuFreq_limit = cpuFreq_limit,
    upBW_limit = upBW_limit,

    minutes = 5,

    comm_range_static = comm_range_static,
    comm_range_moving = comm_range_moving,

    vel_thr = vel_thr,

    Solve_Method = Solve_Method,
    priorities = priorities,
    weights = weights,
    constraints = constraints,

    sim_name = str([c.name for c in constraints]).replace(",","_").replace("'",""),
    batch = batch,
    migrate = True
)
sim.run_simulation()
sim.print_stats()
#sim.print_trajectories()
