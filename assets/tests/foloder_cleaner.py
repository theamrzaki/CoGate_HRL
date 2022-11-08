import os 
import glob 

def delete_folder_except_for_random(folder_path):

    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('_Random_integers_1_10.txt'):
            pass
        elif cleanupFile.endswith('.png'):
            pass
        else:
            os.remove(cleanupFile)





import os
rootdir = 'sims'
folders = ["(U_200)(W_20)"]
exps = ["(AD_HOC)",
"(NO_OFFLOADING)",
"(DELAY_PERCEPTION_QUALITY_IN1OBJ)",    
"(DELAY_ONLY)",
"(DELAY_PERCEPTION_QUALITY)([[]1, 2[]])(5)",
"(DELAY_PERCEPTION_QUALITY)([[]1, 2[]])(20)",
"(DELAY_PERCEPTION_QUALITY)([[]2, 3[]])(5)",
"(DELAY_PERCEPTION_QUALITY)([[]2, 3[]])(20)",
"(DELAY_PERCEPTION_QUALITY)([[]2, 3[]])(10)",
"(DELAY_PERCEPTION_QUALITY_AWARNESS)",
"(DELAY_PERCEPTION)([[]1, 2[]])",
"(DELAY_PERCEPTION)([[]2, 3[]])"]
for f in folders:
    for a in range(1,500):
        folder_path = f+"/[[]A_"+str(a)+"[]]" 

        for e in exps:
            
            
            try:
                delete_folder_except_for_random(folder_path\
                                            + "/" + e)
                os.rmdir("/home/amr/Desktop/Projects/PlatoonMigrate/"  + "sims/"+ f + "/[A_"+str(a)+"]/"+e.replace("[]","")  )
                print("del")
            except Exception as exc:
                pass
            