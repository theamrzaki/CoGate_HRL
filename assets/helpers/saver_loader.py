import pickle
from src.decisions.MultiAgent.Delay_Perception_Quality_utility_VDN import CentralisedAgents

def save(obj,filename):
    pickle.dump( obj, open( "/home/zaki/Desktop/Projects/PlatoonMigrate/" +"assets/pickles/"+filename+".pkl", "wb" ) )


def load(filename):
    return pickle.load( open( "/home/zaki/Desktop/Projects/PlatoonMigrate/" +"assets/pickles/"+filename+".pkl", "rb" ) )