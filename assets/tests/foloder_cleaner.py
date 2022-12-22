import os 
import glob 
from tqdm import tqdm

def delete_folder_except_for_random(folder_path):

    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/pathloss-newintersection/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('_Random_integers_1_10.txt'):
            pass
        #elif cleanupFile.endswith('.png'):
        #    pass
        else:
            os.remove(cleanupFile)





import os
rootdir = 'sims/pathloss'
folders = ["(U_40)(W_15)(30m)","(U_60)(W_15)(30m)","(U_80)(W_15)(30m)","(U_100)(W_15)(30m)","(U_120)(W_15)(30m)"]
exps = ["(AD_HOC)",
"(NO_OFFLOADING)",
"(DELAY_PERCEPTION_QUALITY_IN1OBJ)",    
"(DELAY_ONLY)",
"(DELAY_PERCEPTION_QUALITY)([[]5, 6[]])(5)",
"(DELAY_PERCEPTION_QUALITY)([[]5, 6[]])(20)",
"(DELAY_PERCEPTION_QUALITY)([[]2, 3[]])(5)",
"(DELAY_PERCEPTION_QUALITY)([[]2, 3[]])(20)",
"(DELAY_PERCEPTION_QUALITY)([[]2, 3[]])(10)",
"(DELAY_PERCEPTION_QUALITY_AWARNESS)",
"(DELAY_PERCEPTION)([[]5, 6[]])",
"(DELAY_PERCEPTION)([[]2, 3[]])",
"(DELAY_PERCEPTION_QUALITY_PATHLOSS)",
"(DELAY_PERCEPTION_QUALITY_PathLoss_MTHG)"]

for f in folders:
    for a in tqdm(range(1,500)):
        folder_path = f+"/[[]A_"+str(a)+"[]]" 

        for e in exps:
            
            
            try:
                delete_folder_except_for_random(folder_path\
                                            + "/" + e)
                os.rmdir("/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "sims/pathloss-newintersection/"+ f + "/[A_"+str(a)+"]/"+e.replace("[]","")  )
                print("del")
            except Exception as exc:
                pass
            