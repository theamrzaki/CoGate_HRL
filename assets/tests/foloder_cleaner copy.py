import os 
import glob 
from tqdm import tqdm

def delete_folder_except_for_random(folder_path):

    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/users-Quality-cluster-cpu-exec/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('_Random_integers_1_10.txt'):
            pass
        #elif cleanupFile.endswith('.png'):
        #    pass
        else:
            os.remove(cleanupFile)





import os
rootdir = 'sims'
folders = ["(U_30)(1m)(RoundPostive-small-0.7)","(U_30)(3m)(RoundPostive-small-0.7)","(U_30)(5m)(RoundPostive-small-0.7)","(U_30)(7m)(RoundPostive-small-0.7)","(U_30)(9m)(RoundPostive-small-0.7)"]
exps = ["(DELAY_PERCEPTION_QUALITY_UTILITY_FCS)","(DELAY_PERCEPTION_QUALITY_UTILITY)","(DELAY_PERCEPTION)","(NO_OFFLOADING)","(Random)"]
for f in folders:
    for a in tqdm(range(1,500)):
        folder_path = f+"/[[]A_"+str(a)+"[]]" 

        for e in exps:
            
            
            try:
                delete_folder_except_for_random(folder_path\
                                            + "/" + e)
                os.rmdir("/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "sims/users-Quality-cluster-cpu-exec/"+ f + "/[A_"+str(a)+"]/"+e.replace("[]","")  )
                print("del")
            except Exception as exc:
                pass

            