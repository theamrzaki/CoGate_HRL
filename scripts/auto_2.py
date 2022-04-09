from tqdm import tqdm
import subprocess
import os 
import glob 
import shutil

command = "python3.9 /home/zaki/Desktop/Projects/PlatoonMigrate/static_deployment.py"
args_names = ["users","batch"]

users = [80,90,100]
#simulation_type = "coop"
simulation_type = "delay"
batch_size = 1
inner_size = 3



def delete_folder_except_for_random(folder_path):
    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('_Random_integers_1_10.txt'):
            pass
        else:
            os.remove(cleanupFile)


def prepare_command(command,args_names,user,i):
    command += " --" + args_names[0] + " " + str(user)
    command += " --" + args_names[1] + " [A_" + str(i)+"]"
    return command


if simulation_type == "coop":
    simulation_type_folder = "(prior_(2, 1))"
elif simulation_type == "delay":
    simulation_type_folder = "(prior_(1, 2))"

for u in tqdm(users):
    for i in range(1,inner_size+1):
        successful = False
        while not successful:
            print("user:"+str(u))
            commadnd_str =  prepare_command(command,args_names,u,i)      
            process = subprocess.run(commadnd_str, shell=True)
            folder_name = "(users_"+str(u)+")"+simulation_type_folder+"(range_ dir_vel_ deadline)"+"_(A_"+str(i)+")"
            if process.returncode == 0:
                #shutil.rmtree("/home/zaki/Desktop/Projects/PlatoonMigrate/" +"/sims/" + str(u) + '_users' + "/" + simulation_type + "/" + folder_name)
                delete_folder_except_for_random(str(u) + '_users' + "/" + simulation_type + "/" + folder_name)
                successful = True
            elif process.returncode ==1:
                shutil.rmtree("/home/zaki/Desktop/Projects/PlatoonMigrate/" +"/sims/" + str(u) + '_users' + "/" + simulation_type + "/" + folder_name)
                successful = False


