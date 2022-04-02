import pickle

def save(obj,filename):
    pickle.dump( obj, open( "assets/pickles/"+filename+".pkl", "wb" ) )


def load(filename):
    return pickle.load( open( "assets/pickles/"+filename+".pkl", "rb" ) )