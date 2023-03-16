
import argparse
import ast
from pickle import TRUE

from entities.type    import SolveMethod,Constraints,SystemModel
from src.controller import simulation

num_users = 10
num_moving_workers = 0

comm_range_static = 20 #meter #range of RSU
comm_range_moving = 80 #meter  #association range
interferance_range = 500

quality_memory = 20
vel_thr = 5.0
moving_workers = True
batch = "[A_01]"
experiment_name = "test"

Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY
System_Model = SystemModel.ONE_LEVEL_OFFLOADING
DQN_Train = True
priorities = [2,1]
weights = {"alpha":1,"beta":1} #didn't affect the system 
constraints = [Constraints.range,Constraints.deadline]
perception_limit = [1,2]
quality_limit = [1,2]
trajectories = "/home/zaki/Desktop/Projects/PlatoonMigrate/assets/paths/"#/out"
car_sensor_range = 30 ####70 #car traiangular sensor range
perception_range = 10 #area of interset around vehicle
A = 1
c = 3
cpuFreq_static_limit = [c+1*A,c+1.5*A,c+2*A]
cpuFreq_moving_limit = [5,6,7]#not used #https://ark.intel.com/content/www/us/en/ark/products/193744/intel-xeon-e2254ml-processor-8m-cache-1-70-ghz.html
cluster_modifier = 2.3

arguments= True
#region arguments
if arguments:
    parser = argparse.ArgumentParser(description='Description of your program')
    parser.add_argument('--experiment_name',default="testing", help='Experiment Name', required=True)
    parser.add_argument('--trajectories',default="Intersection", help='trajectories path', required=True)
    parser.add_argument('--users',default=50, help='Number of Users', required=True)
    parser.add_argument('--moving_workers',default=50, help='Number of Moving workers', required=True)
    parser.add_argument('--batch',default="[A_1]", help='batch NAME', required=True)
    parser.add_argument('--Solve_Method',default="DELAY_PERCEPTION", help='Solving method either (Delay_Perception or DELAY_ONLY)', required=True)
    parser.add_argument('--System_Model',default="ONE_LEVEL_OFFLOADING", help='System Model Chosen either (ONE_LEVEL_OFFLOADING or MULTI_LEVEL_OFFLOADING)', required=True)
    parser.add_argument('--priorities',default="perception_first", help='Priority of solving the Delay_Perception either ([2,1] or [1,2])', required=True)
    parser.add_argument('--perception_limit',default="perception_limit", help='[1,2] or [2,3]', required=False)
    parser.add_argument('--quality_limit',default="quality_limit", help='[-3,-4] or [-2,-3]', required=False)
    parser.add_argument('--quality_memory',default="quality_memory", help='5 or 20', required=False)
    parser.add_argument('--association_range',default="association_range", help='10,30,50,70', required=False)
    parser.add_argument('--cpu_base',default="cpu_base", help='10,30,50,70', required=False)
    parser.add_argument('--cluster_modifier',default="cluster_modifier", help='10,30,50,70', required=False)

    #parser.add_argument('--DQN_Train',default="True", help='for case of Hybrid, would training occur or not', required=True)

    args = vars(parser.parse_args())
    
    experiment_name = str(args["experiment_name"])
    num_users = int(args["users"])
    num_moving_workers = int(args["moving_workers"])
    if args["association_range"] is not None:
        comm_range_moving = int(args["association_range"])
    if args["cpu_base"] is not None:
        c = float(args["cpu_base"])
        cpuFreq_static_limit = [c+1*A,c+2*A,c+3*A]
    if args["cluster_modifier"] is not None:
        cluster_modifier = float(args["cluster_modifier"])

    if args["trajectories"] is not None:
        trajectories += args["trajectories"]
        trajectories_title = args["trajectories"]
    #else:
    #trajectories += "Intersection-more-buses"
    trajectories += "/out"

    batch = args["batch"]
    if args["perception_limit"] is not None:
        perception_limit = ast.literal_eval(str(args["perception_limit"]).replace("_",","))
    if args["quality_limit"] is not None:
        quality_limit = ast.literal_eval(str(args["quality_limit"]).replace("_",","))
    if args["quality_memory"] is not None:
        quality_memory = ast.literal_eval(args["quality_memory"])

    if str(args["Solve_Method"]) == "DELAY_PERCEPTION":
        Solve_Method = SolveMethod.DELAY_PERCEPTION
    elif  str(args["Solve_Method"]) == "Random":
        Solve_Method = SolveMethod.Random
    elif  str(args["Solve_Method"]) == "DELAY_ONLY_HEURISTIC":
        Solve_Method = SolveMethod.DELAY_ONLY_HEURISTIC
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_HEURISTIC":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_HEURISTIC
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_MTHG":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_MTHG
    elif  str(args["Solve_Method"]) == "DELAY_ONLY_MTHG":
        Solve_Method = SolveMethod.DELAY_ONLY_MTHG
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_MULTI_TIER":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_MULTI_TIER
    elif  str(args["Solve_Method"]) == "PERCEPTION_ONLY":
        Solve_Method = SolveMethod.PERCEPTION_ONLY
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_HEURISTIC_MULTI_TIER_HEURISTIC":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_HEURISTIC_MULTI_TIER_HEURISTIC
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_AWARNESS":#for now, it would be no acc in the quality metric
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_AWARNESS
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_JUST_CONSTRAINT":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_JUST_CONSTRAINT
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_PATHLOSS":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_PATHLOSS
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_PathLoss_MTHG":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_PathLoss_MTHG
    elif str(args["Solve_Method"]) == "Delay_Perception_Quality_PathLoss_simple":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_PathLoss_simple
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_FCS": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_FCS

    #-------------System Model-----------------#
    if str(args["System_Model"]) == "ONE_LEVEL_OFFLOADING":
        System_Model = SystemModel.ONE_LEVEL_OFFLOADING
    elif  str(args["System_Model"]) == "MULTI_LEVEL_OFFLOADING":
        System_Model = SystemModel.MULTI_LEVEL_OFFLOADING
    elif  str(args["System_Model"]) == "HYBRID":
        System_Model = SystemModel.HYBRID
    elif  str(args["System_Model"]) == "HYBRID_DQN":
        System_Model = SystemModel.HYBRID_DQN
    elif  str(args["System_Model"]) == "NO_OFFLOADING":
        System_Model = SystemModel.NO_OFFLOADING
    elif  str(args["System_Model"]) == "AD_HOC":
        System_Model = SystemModel.AD_HOC


    if str(args["priorities"]) == "perception_first":
        priorities = [2,1]
    elif  str(args["priorities"]) == "delay_first":
        priorities = [1,2]


    #if str(args["DQN_Train"]) == "True":
    #    DQN_Train = True
    #elif  str(args["DQN_Train"]) == "False":
    #    DQN_Train = False
    DQN_Train = False
#endregion


if arguments== False:
    trajectories += "RoundPostive-small-0.5"
    trajectories += "/out"
    trajectories_title = "RoundPostive-small-0.5"

upBW_DSRC_limit = [15,18]
upBW_LTE_limit = [20,21]
perception_mask = ["vertical","horizontal"]
power_static = 83 #Thermal Design Power (TDP) Joules/sec
power_moving = 25 #Thermal Design Power (TDP) Joules/sec


sim = simulation(
    experiment_name = experiment_name,
    trajectories = trajectories,
    trajectories_title = trajectories_title,
    moving_workers = moving_workers,
    num_users = num_users,
    num_moving_workers = num_moving_workers,
    cpuFreq_static_limit = cpuFreq_static_limit,
    cpuFreq_moving_limit = cpuFreq_moving_limit,
    cpu_base = c,
    cluster_modifier = cluster_modifier,
    upBW_DSRC_limit = upBW_DSRC_limit,
    upBW_LTE_limit = upBW_LTE_limit,
    power_static = power_static,
    power_moving = power_moving,
    perception_limit=perception_limit,
    quality_limit = quality_limit,

    minutes = 1,
    quality_memory = quality_memory,

    comm_range_static = comm_range_static,
    comm_range_moving = comm_range_moving,
    interferance_range = interferance_range,
    perception_mask = perception_mask,
    car_perception_range = car_sensor_range,
    perception_range = perception_range,

    vel_thr = vel_thr,

    System_Model = System_Model,
    Solve_Method = Solve_Method,
    DQN_Train = DQN_Train,
    priorities = priorities,
    weights = weights,
    constraints = constraints,

    batch = batch,
    migrate = True
)
sim.run_simulation()
sim.print_stats()
sim.print_trajectories()
