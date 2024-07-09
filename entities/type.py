from enum import Enum

class type(Enum):
    worker = 1
    user = 2

class Worker_Type(Enum):
    static = 0
    Moving = 1


"""
https://github.com/diogomg/MobFogSim/blob/master/src/org/fog/vmmobile/constants/Directions.java
"""
class Directions(Enum):
    NONE = 0
    EAST = 1
    NORTHEAST = 2
    NORTH = 3
    NORTHWEST = 4
    WEST = 5
    SOUTHWEST = 6
    SOUTH = 7
    SOUTHEAST = 8


class SolveMethod(Enum):
    DELAY_PERCEPTION = 1
    Random_fixed2 = 2
    DELAY_PERCEPTION_HEURISTIC  = 3
    DELAY_ONLY  = 4
    DELAY_ONLY_MTHG = 5
    DELAY_PERCEPTION_MTHG = 6
    DELAY_PERCEPTION_MULTI_TIER = 7
    PERCEPTION_ONLY_FIX = 8
    DELAY_PERCEPTION_QUALITY_UTILITY_MINDELAY = 9
    DELAY_PERCEPTION_QUALITY_PathLoss_MTHG = 10
    DELAY_PERCEPTION_QUALITY_PATHLOSS = 11
    DELAY_PERCEPTION_QUALITY_PathLoss_simple = 12
    DELAY_PERCEPTION_QUALITY_UTILITY = 13
    DELAY_PERCEPTION_QUALITY_UTILITY_FCS = 14
    DELAY_PERCEPTION_PEER = 15
    DELAY_PERCEPTION_PEER_NO_LOAD_DIST = 16
    DELAY_PERCEPTION_PEER_GA = 17
    DELAY_PERCEPTION_QUALITY_UTILITY_VDN = 18
    DELAY_PERCEPTION_QUALITY_MUTUAL_BENEFIT = 19
    DELAY_PERCEPTION_QUALITY_UTILITY_MULTILIB_VDN = 20
    DELAY_PERCEPTION_QUALITY_UTILITY_STABLEBASELINE = 21
    DELAY_PERCEPTION_QUALITY_UTILITY_random_scheule_budget = 22
    DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget = 23
    DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget_lyapnouv = 24
    DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget_lyapnouv_fixed = 25
    DELAY_PERCEPTION_QUALITY_UTILITY_HRL = 26
class SystemModel(Enum):
    ONE_LEVEL_OFFLOADING = 0
    PEER_OFFLOADING = 1
    HYBRID = 2
    HYBRID_DQN = 3
    NO_OFFLOADING = 4
    AD_HOC = 5
    DQN = 6
    CREATE_DATA_SET = 7


class Constraints(Enum):
    range = 0
    dir_vel = 1
    deadline = 2
    LTE_Limit = 3