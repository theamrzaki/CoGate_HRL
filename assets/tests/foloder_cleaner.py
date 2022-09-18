import os 
import glob 

def delete_folder_except_for_random(folder_path):

    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('_Random_integers_1_10.txt'):
            pass
        else:
            os.remove(cleanupFile)





import os
rootdir = 'sims'
folders = ["(U_90)(W_50)","(U_90)(W_60)","(U_90)(W_70)","(U_90)(W_80)","(U_90)(W_90)","(U_90)(W_100)","(U_90)(W_110)","(U_90)(W_120)"]
exps = ["(DELAY_PERCEPTION_QUALITY_JUST_CONSTRAINT)()"]
for f in folders:
    for a in range(1,16):
        folder_path = f+"/[[]A_"+str(a)+"[]]" 

        for e in exps:
            
            delete_folder_except_for_random(folder_path\
                                            + "/" + e)
            try:
                os.rmdir("/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "sims/"+ f + "/[A_"+str(a)+"]/"+e  )
                print("del")
            except:
                pass
            