from tqdm import tqdm
import subprocess
import os 
import glob 
import shutil

command = "python3.9 /home/zaki/Desktop/Projects/PlatoonMigrate/static_deployment.py"
args_names = ["users","moving_workers","batch","Solve_Method","priorities"]

users = 90
Moving_Workers = [170]
Solve_Method_List = ["DELAY_PERCEPTION_HEURISTIC","DELAY_PERCEPTION_MULTI_TIER_NEW_OPTIMIZATION","DELAY_PERCEPTION_HEURISTIC_MULTI_TIER_HEURISTIC"]
priorities_List  = ["perception_first"]

batch_size = 1
inner_size = 5



def delete_folder_except_for_random(folder_path):
    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('_Random_integers_1_10.txt'):
            pass
        else:
            os.remove(cleanupFile)


def prepare_command_foldername(command,user,w,solve_method,system_model,priority,i):
    command += " --" + "users" + " " + str(user)
    command += " --" + "moving_workers"+ " " + str(w)
    command += " --" + "Solve_Method"+ " "  + str(solve_method)
    command += " --" + "System_Model"+ " "  + str(system_model)
    command += " --" + "priorities" + " " + str(priority)
    command += " --" + "batch" + " " + " [A_" + str(i)+"]"

    folder_name = "("+str(solve_method)+")"+"("+str(priority)+")"
    return command, folder_name


for w in tqdm(Moving_Workers):
    print("---------------" + "user:"+str(users), "moving_workers:"+str(w) +"---------------")
    for i in range(1,inner_size+1):
        print("---------------" + "[A_" + str(i)+"]"+"---------------")
        for solve_method in Solve_Method_List:
            if solve_method == "DELAY_PERCEPTION":
                for priority in priorities_List:
                    commadnd_str, folder_name =  prepare_command_foldername(command,users,w,solve_method,"ONE_LEVEL_OFFLOADING",priority,i)      
                    print(folder_name)
                    process = subprocess.run(commadnd_str, shell=True)
                    delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                                  + "/" + "[[]A_"+str(i)+"[]]"\
                                                  + "/" + folder_name)
            
            elif solve_method == "DELAY_PERCEPTION_MULTI_TIER_NEW_OPTIMIZATION" or solve_method == "DELAY_PERCEPTION_MULTI_TIER" or solve_method == "DELAY_PERCEPTION_HEURISTIC_MULTI_TIER_HEURISTIC":
                commadnd_str, folder_name =  prepare_command_foldername(command,users,w,solve_method,"MULTI_LEVEL_OFFLOADING",priorities_List[0],i)      
                print(folder_name)
                process = subprocess.run(commadnd_str, shell=True)
                delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                                + "/" + "[[]A_"+str(i)+"[]]"\
                                                + "/" + folder_name)
            
            
            else:
                commadnd_str, folder_name =  prepare_command_foldername(command,users,w,solve_method,"ONE_LEVEL_OFFLOADING","None",i)      
                print(folder_name)
                process = subprocess.run(commadnd_str, shell=True)
                delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                                + "/" + "[[]A_"+str(i)+"[]]"\
                                                + "/" + folder_name)