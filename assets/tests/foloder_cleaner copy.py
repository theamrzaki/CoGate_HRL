import os 
import glob 
from tqdm import tqdm

def delete_folder_except_for_random(folder_path):

    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/users-Quality-cluster/"+ folder_path + "/*"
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
folders = ["(U_50)(50m)(RoundPostive-small-0.3)","(U_50)(50m)(RoundPostive-small-0.4)","(U_50)(50m)(RoundPostive-small-0.5)","(U_50)(50m)(RoundPostive-small-0.6)","(U_50)(50m)(RoundPostive-small-0.7)"]
exps = ["(NO_OFFLOADING)","(Random)([[]5, 6[]])(5)","(DELAY_PERCEPTION)([[]5, 6[]])([[]5, 6[]])(5)","(DELAY_PERCEPTION_QUALITY_UTILITY)([[]5, 6[]])(5)","(DELAY_PERCEPTION_QUALITY_UTILITY_CLUSTER)([[]5, 6[]])(5)"]
for f in folders:
    for a in tqdm(range(1,500)):
        folder_path = f+"/[[]A_"+str(a)+"[]]" 

        for e in exps:
            
            
            try:
                delete_folder_except_for_random(folder_path\
                                            + "/" + e)
                os.rmdir("/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "sims/users-Quality-cluster/"+ f + "/[A_"+str(a)+"]/"+e.replace("[]","")  )
                print("del")
            except Exception as exc:
                pass

            