from tqdm import tqdm
import subprocess
import os 
import glob 
import shutil

command = "python3.9 /home/zaki/Desktop/Projects/PlatoonMigrate/static_deployment.py"
args_names = ["users","batch"]

users = [50,50,70,80,90,100,110]
batch_size = 1
inner_size = 3



def delete_folder_except_for_random(folder_path):
    folder_path = os.getcwd() + "/sims/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('snaps') or cleanupFile.endswith('_RandomNumbers_1.txt') or cleanupFile.endswith("_RandomNumbers_power_reqs_int.txt") or cleanupFile.endswith("_RandomNumbers_power.txt"):
            pass
        else:
            os.remove(cleanupFile)


def prepare_command(command,args_names,user,i):
    command += " --" + args_names[0] + " " + str(user)
    command += " --" + args_names[1] + " [A_" + str(i)+"]"
    return command

for u in tqdm(users):
    for i in range(inner_size):
        successful = False
        while not successful:
            print("user:"+str(u))
            commadnd_str =  prepare_command(command,args_names,u,i)      
            process = subprocess.run(commadnd_str, shell=True)
            folder_name = "(users_"+str(u)+")"+"(prior_[2, 1])OPTIMIZE"+"_['range'_ 'dir_vel'_ 'deadline']"+"_[A_"+str(i)+"]"
            if process.returncode == 0:
                shutil.rmtree(os.getcwd()+"/sims/" + folder_name)
                successful = True
            elif process.returncode ==1:
                shutil.rmtree(os.getcwd()+"/sims/" + folder_name)
                successful = False


