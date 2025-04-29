
import argparse
import ast
from pickle import TRUE

from entities.type    import SolveMethod,Constraints,SystemModel
from src.controller import simulation
from assets.helpers import sorters
from src.decisions.MultiAgent.CentralisedAgents import CentralisedAgents
from src.decisions.MultiAgent.Qmixer import QMIXMixer,QMIXMixer_attention,QMIXMixer_GNN,QMIXMixer_simple
from src.decisions.MultiAgent.DuelingLSTMCritic import DuelingLSTMCritic
from src.decisions.MultiAgent.EpisodeBuffer import EpisodeBuffer
from src.decisions.MultiAgent.EpisodeMemory import EpisodeMemory
from src.decisions.MultiAgent.single_agent import SingleAgent

import os
import sys
from src.decisions.HRL import model
#root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '/home/zaki/Desktop/Projects/PlatoonMigrate/src/decisions/HRL/model.py'))
#sys.path.append(root_dir)

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src/decisions/HRL')))
from model import HierarchicalRLModel

class DQRN_Hyp():
    batch_size = 100
    gamma = 0.90
    learning_rate = 1e-3
    target_update_period = 30
    train_freq = 10
    eps_start = 1.0
    eps_end = 0.001
    eps_decay = 0.9995
    tau = 1e-2
    batch_sample = True
    lookup_step = 1
    min_epi_num = 200
    max_epi_len = 50
    max_epi_num = 1000
    n_agents = 10
    #env = Switch(num_agents=n_agents)
    
num_users = 120
subsetusers = 20
comm_range_moving = 50 #meter  #association range

batch = "[A_01]"
experiment_name = "test"
#SolveMethod.DELAY_PERCEPTION_PEER_NO_LOAD_DIST
#DELAY_PERCEPTION_QUALITY_UTILITY_HRL
#DELAY_PERCEPTION_QUALITY_UTILITY
#DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION
#LOAD_DIST_BASELINE2
#LOAD_DIST_PRICE_BASELINE
Solve_Method = SolveMethod.DOUBLE_AUCTION_DRL
System_Model = SystemModel.ONE_LEVEL_OFFLOADING

trajectories = "/home/zaki/Desktop/Projects/PlatoonMigrate/assets/paths/"#/out"
car_sensor_range = [1,5,10,15,20] 
perception_range = 10
A = 1
c = 5
agg_latency = 2e8
c = 1
cpuFreq_static_limit = [c+1*A,c+2*A]
bid_factor = c
bids = [a*bid_factor for a in [2,4]]#sfd89ua908dfud98gud9f8
upBW_DSRC_limit = [15,16,17,18]
deadline = 0.4
peer_limit = 4
model_name = "28April1757-20agents-4workers-20002-128batch-5000kreplay-0.4-noevalx10--DoubleAuction-workerutilfixed-withbudget-untruthful-"




#model_name ="26August1507-20agents-ifANYRover5-1e3-WITHLoad2k-WITHBIDpricex0.5-Rounded-FixedPen1k-23000-100batch-500kreplay-0.4-1e-4-4e8"
##model_name = "14August0300-20agents-WITHLoad-WITHBid-TopDead1000-Load1000-EXP500-single10-23000-256batch-1000kreplay-0.4-1e-4-4e8"
#model_name = "13May-Interdata-QMIXNormalBetterMixer-agnetNormal-pendead50-pensingle100-10agents-lyapnouv50-SimpleCPU-54k-4e8-0.3-100batch-200kreplay-10-50-lr1e-4-budget3-6-eps0.99987"
budget = True
required_budget = 5#random from 5-8
random_scheule_budget  = False
limit_50percent = False
limit_10percent = False


arguments= True
#region arguments
if arguments:
    random_scheule_budget  = False
    limit_50percent = False
    limit_10percent = False
    parser = argparse.ArgumentParser(description='Description of your program')
    parser.add_argument('--experiment_name',default="testing", help='Experiment Name', required=False)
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
    #parser.add_argument('--bid_base',default="bid_base", help='1', required=False)
    parser.add_argument('--cluster_modifier',default="cluster_modifier", help='10,30,50,70', required=False)
    parser.add_argument('--deadline',default="deadline", help='0.4,0.5,0.6,0.7', required=False)
    parser.add_argument('--peer_limit',default="peer_limit", help='2,3,4', required=False)
    parser.add_argument('--sensor_range',default="20", help='2,3,4', required=False)
    parser.add_argument('--model_name',default=".", help='2,3,4', required=False)
    parser.add_argument('--bid_factor',default=".", help='2,3,4', required=False)
    parser.add_argument('--subsetusers',default=".", help='2,3,4', required=False)
    parser.add_argument('--required_budget')
    
    #parser.add_argument('--DQN_Train',default="True", help='for case of Hybrid, would training occur or not', required=True)

    args = vars(parser.parse_args())
    
    experiment_name = str(args["experiment_name"])
    num_users = int(args["users"])
    num_moving_workers = int(args["moving_workers"])
    if args["association_range"] is not None:
        comm_range_moving = int(args["association_range"])
    ##if "sensor_range" in args.keys():
    ##    car_sensor_range = [int(args["sensor_range"])]
    ##    print(car_sensor_range)
    if "model_name" in args.keys():
        model_name = args["model_name"]
        print("aaamodel_name",model_name)
    if args["cpu_base"] is not None:
        c = float(args["cpu_base"])
        cpuFreq_static_limit = [c+1*A,c+2*A]
    if args["bid_factor"] is not None:
        bid_factor = c#float(args["bid_factor"])
        bids = [a*bid_factor for a in [0.1,0.11]]
    if args["subsetusers"] is not None:
        subsetusers = int(args["subsetusers"])
        
    #if args["bid_base"] is not None:
    #    bid_base = float(args["bid_base"])
    #    bid_limits = [bid_base+1*A,bid_base+2*A]
    if args["required_budget"] is not None:
        required_budget = int(args["required_budget"])
    if args["cluster_modifier"] is not None:
        cluster_modifier = float(args["cluster_modifier"])
    if args["deadline"] is not None:
        deadline = float(args["deadline"])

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
    elif str(args["Solve_Method"]) == "DOUBLE_AUCTION":
        Solve_Method = SolveMethod.DOUBLE_AUCTION
    elif  str(args["Solve_Method"]) == "Random_fixed2":
        Solve_Method = SolveMethod.Random_fixed2
    elif  str(args["Solve_Method"]) == "PERCEPTION_ONLY_FIX":
        Solve_Method = SolveMethod.PERCEPTION_ONLY_FIX
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_HRL":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_HRL
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_MULTILIB_VDN":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_MULTILIB_VDN
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_MINDELAY":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_MINDELAY
    elif  str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_PATHLOSS":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_PATHLOSS
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_PathLoss_MTHG":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_PathLoss_MTHG
    elif str(args["Solve_Method"]) == "Delay_Perception_Quality_PathLoss_simple":
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_PathLoss_simple
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_random_scheule_budget": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY
        random_scheule_budget = True
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_limit_50percent": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY
        limit_50percent = True
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_limit_10percent": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY
        limit_10percent = True
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_FCS": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_FCS
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_PEER": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_PEER
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_PEER_NO_LOAD_DIST": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_PEER_NO_LOAD_DIST
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_PEER_NO_LOAD_DIST_AUCTION
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_PEER_GA": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_PEER_GA
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_VDN": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_VDN
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_MUTUAL_BENEFIT": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_MUTUAL_BENEFIT
    elif str(args["Solve_Method"]) == "DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget_lyapnouv_fixed": 
        Solve_Method = SolveMethod.DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget_lyapnouv_fixed
    elif str(args["Solve_Method"]) == "LOAD_DIST_BASELINE": 
        Solve_Method = SolveMethod.LOAD_DIST_BASELINE2
    elif str(args["Solve_Method"]) == "LOAD_DIST_PRICE_BASELINE": 
        Solve_Method = SolveMethod.LOAD_DIST_PRICE_BASELINE
    elif str(args["Solve_Method"]) == "CREATE_DATA_SET":
        Solve_Method = SystemModel.CREATE_DATA_SET

    elif str(args["Solve_Method"]) == "DOUBLE_AUCTION_DRL":
        Solve_Method = SolveMethod.DOUBLE_AUCTION_DRL
        
    #-------------System Model-----------------#
    if str(args["System_Model"]) == "ONE_LEVEL_OFFLOADING":
        System_Model = SystemModel.ONE_LEVEL_OFFLOADING
    elif  str(args["System_Model"]) == "PEER_OFFLOADING":
        System_Model = SystemModel.PEER_OFFLOADING
    elif  str(args["System_Model"]) == "HYBRID":
        System_Model = SystemModel.HYBRID
    elif  str(args["System_Model"]) == "HYBRID_DQN":
        System_Model = SystemModel.HYBRID_DQN
    elif  str(args["System_Model"]) == "NO_OFFLOADING":
        System_Model = SystemModel.NO_OFFLOADING
    elif  str(args["System_Model"]) == "AD_HOC":
        System_Model = SystemModel.AD_HOC


    if args["peer_limit"] is not None:
        peer_limit = int(args["peer_limit"])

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
    trajectories += "Intersection-simple-all-directions"
    trajectories += "/out"
    trajectories_title = "Intersection-simple-all-directions"

#params to be deleted
moving_workers = True
num_moving_workers = 0
comm_range_static = 20 #meter #range of RSU
interferance_range = 500
quality_memory = 20
vel_thr = 5.0
DQN_Train = True
priorities = [2,1]
weights = {"alpha":1,"beta":1} #didn't affect the system 
constraints = [Constraints.range,Constraints.deadline]
perception_limit = [1,2]
quality_limit = [1,2]
upBW_LTE_limit = [20,21]
perception_mask = ["vertical","horizontal"]
power_static = 83 #Thermal Design Power (TDP) Joules/sec
power_moving = 25 #Thermal Design Power (TDP) Joules/sec
cpuFreq_moving_limit = [5,6,7]#not used #https://ark.intel.com/content/www/us/en/ark/products/193744/intel-xeon-e2254ml-processor-8m-cache-1-70-ghz.html
cluster_modifier = 2.3
"""
[2, 3, 0, 3, 3, 2, 0, 2, 3, -1] LB-1.5  Q-CPTO
[1, 1, 0, 3, 0, 3, 2, 2, 3, -1] Agg50 LB-0.7    [[0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3]]
[0, 3, -1, 1, 1, 3, 2, 2, 0, -1] Agg100 LB-0.44 [[0, 1, 3], [0, 1, 3], [2], [0, 1, 3]]
[2, 0, -1, 1, 0, 3, 3, 2, 1, -1] Agg200 LB-0.44 [[0, 1], [0, 1], [2, 3], [2, 3]]
[3, 2, 1, 2, 2, 3, 1, 3, 2, -1]  Agg300 LB-1.5 [-1, [1], [2], [3]]
[1, 2, 3, 2, 2, 1, 3, 1, 2, -1] Agg500 LB-1.5   [-1, [1], [2], [3]]
[0, 3, 2, 3, 3, 0, 2, 0, 3, -1] Agg1000 LB-1.5  [[0], -1, [2], [3]]

"""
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
    bids = bids,
    deadline = deadline,
    cluster_modifier = cluster_modifier,
    upBW_DSRC_limit = upBW_DSRC_limit,
    upBW_LTE_limit = upBW_LTE_limit,
    power_static = power_static,
    power_moving = power_moving,
    perception_limit=perception_limit,
    quality_limit = quality_limit,
    model_name = model_name,
    
    budget=budget, 
    required_budget=required_budget,
    random_scheule_budget = random_scheule_budget,
    limit_50percent = limit_50percent,
    limit_10percent = limit_10percent,
    agg_latency = agg_latency,
    bid_factor = bid_factor,
    
    minutes = 1,
    quality_memory = quality_memory,
    peer_limit = peer_limit,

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
    migrate = True,

    subsetusers = subsetusers,
)
sim.run_simulation()



#optimal
#[3, -1, 3, 2, 2, 3, 1, 3, -1, 1, -1, -1, 2, -1, -1, 2, -1, -1, -1, -1]
#[3, -1, 3, 0, 2, 3, 2, 3, 0, 2, -1, -1, 2, -1, -1, -1, -1, -1, -1, -1]
#[2,  3, 0, 0, 1, 0, 0, 3,  0, 0,  3,  2, 3,  2,  2, 3,  3,  2,  3,  3]
#[3, 2, -1, 2, -1, -1, 3, -1, -1, 0, -1, 3, -1, 3, -1, 3, -1, -1, -1, -1]