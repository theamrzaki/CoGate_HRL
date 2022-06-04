import pickle

def save(obj,filename):
    pickle.dump( obj, open( "/home/zaki/Desktop/Projects/PlatoonMigrate/" +"assets/pickles/"+filename+".pkl", "wb" ) )


def load(filename):
    return pickle.load( open( "/home/zaki/Desktop/Projects/PlatoonMigrate/" +"assets/pickles/"+filename+".pkl", "rb" ) )



def save_snap(obj,exp,filename):
    pickle.dump( obj, open( "/home/zaki/Desktop/Projects/PlatoonMigrate/" +"assets/pickles/snaps/"+exp+"/"+filename+".pkl", "wb" ) )

def load_snap(exp,filename):
    return pickle.load( open( "/home/zaki/Desktop/Projects/PlatoonMigrate/" +"assets/pickles/snaps/"+exp+"/"+filename+".pkl", "rb" ) )