import os 
import glob 
from tqdm import tqdm

def delete_folder_except_for_random(folder_path):

    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/pathloss-2obj/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('_Random_integers_1_10.txt'):
            pass
        #elif cleanupFile.endswith('.png'):
        #    pass
        else:
            os.remove(cleanupFile)





import os
rootdir = 'sims/pathloss-2obj'
folders = ["(U_30)(W_15)(30m)","(U_50)(W_15)(30m)","(U_70)(W_15)(30m)","(U_90)(W_15)(30m)","(U_110)(W_15)(30m)"]
exps = ["(DELAY_PERCEPTION_QUALITY_PATHLOSS)"]
for f in folders:
    for a in tqdm(range(1,500)):
        folder_path = f+"/[[]A_"+str(a)+"[]]" 

        for e in exps:
            
            
            try:
                delete_folder_except_for_random(folder_path\
                                            + "/" + e)
                os.rmdir("/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "sims/pathloss-2obj/"+ f + "/[A_"+str(a)+"]/"+e.replace("[]","")  )
                print("del")
            except Exception as exc:
                pass
            