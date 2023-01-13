import os 
import glob 
from tqdm import tqdm

def delete_folder_except_for_random(folder_path):

    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/"+exp+"/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('_Random_integers_1_10.txt'):
            pass
        #elif cleanupFile.endswith('.png'):
        #    pass
        else:
            os.remove(cleanupFile)





import os
exp = "pathloss-pathlosstrigger-20-20-40ar-10w----60threshold-orange-awarness-constraint-red-noconstraints"
rootdir = 'sims/' + exp
folders = ["(U_40)(W_10)(40m)","(U_60)(W_10)(40m)","(U_80)(W_10)(40m)","(U_100)(W_10)(40m)","(U_120)(W_10)(40m)"]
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
"(DELAY_PERCEPTION)([[]1, 2[]])",
"(DELAY_PERCEPTION)([[]3, 4[]])",
"(DELAY_PERCEPTION_QUALITY_PathLoss_MTHG)",
"(DELAY_PERCEPTION_QUALITY_PathLoss_simple)"]

for f in folders:
    for a in tqdm(range(1,500)):
        folder_path = f+"/[[]A_"+str(a)+"[]]" 

        for e in exps:
            
            
            try:
                delete_folder_except_for_random(folder_path\
                                            + "/" + e)
                os.rmdir("/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "sims/"+exp+"/"+ f + "/[A_"+str(a)+"]/"+e.replace("[]","")  )
                print("del")
            except Exception as exc:
                pass
            