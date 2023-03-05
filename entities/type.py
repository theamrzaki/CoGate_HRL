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
    LL = 0
    DELAY_PERCEPTION = 1
    Random = 2
    DELAY_PERCEPTION_HEURISTIC  = 3
    DELAY_ONLY  = 4
    DELAY_ONLY_MTHG = 5
    DELAY_PERCEPTION_MTHG = 6
    DELAY_PERCEPTION_MULTI_TIER = 7
    DELAY_PERCEPTION_MULTI_TIER_NEW_OPTIMIZATION = 8
    #DELAY_PERCEPTION_HEURISTIC_MULTI_TIER = 8
    PERCEPTION_ONLY = 9
    DELAY_PERCEPTION_HEURISTIC_MULTI_TIER_HEURISTIC = 10
    DELAY_PERCEPTION_QUALITY = 11
    DELAY_PERCEPTION_QUALITY_IN1OBJ = 12
    DELAY_PERCEPTION_QUALITY_JUST_CONSTRAINT = 13
    DELAY_PERCEPTION_QUALITY_HEURISTIC = 14
    DELAY_PERCEPTION_QUALITY_AWARNESS  = 15
    DELAY_PERCEPTION_QUALITY_PathLoss_MTHG = 16
    DELAY_PERCEPTION_QUALITY_PATHLOSS = 17
    DELAY_PERCEPTION_QUALITY_PathLoss_simple = 18
    DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER = 19
    DELAY_PERCEPTION_QUALITY_UTILITY = 20
    DELAY_PERCEPTION_QUALITY_UTILITY_FCS = 21
class SystemModel(Enum):
    ONE_LEVEL_OFFLOADING = 0
    MULTI_LEVEL_OFFLOADING = 1
    HYBRID = 2
    HYBRID_DQN = 3
    NO_OFFLOADING = 4
    AD_HOC = 5
    DQN = 6


class Constraints(Enum):
    range = 0
    dir_vel = 1
    deadline = 2
    LTE_Limit = 3