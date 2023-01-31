import os 
import glob 
from tqdm import tqdm

def delete_folder_except_for_random(folder_path):

    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/"+exp+"/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        #if cleanupFile.endswith('_Random_integers_1_10.txt'):
        #    pass
        #elif cleanupFile.endswith('.png'):
        #    pass
        #else:
        os.remove(cleanupFile)





import os
exp = "workers"
rootdir = 'sims/' + exp
folders = ["(U_120)(W_10)(40m)","(U_120)(W_15)(40m)","(U_120)(W_20)(40m)","(U_120)(W_25)(40m)","(U_120)(W_30)(40m)"]
exps = [
"(DELAY_PERCEPTION_QUALITY)([[]5, 6[]])(5)",
"(DELAY_PERCEPTION_QUALITY)([[]5, 6[]])(20)",
"(DELAY_PERCEPTION_QUALITY)([[]2, 3[]])(5)",
"(DELAY_PERCEPTION_QUALITY)([[]2, 3[]])(20)",
"(DELAY_PERCEPTION_QUALITY)([[]2, 3[]])(10)",
]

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
            