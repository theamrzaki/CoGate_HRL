from tqdm import tqdm
import subprocess
import os 
import glob 
import shutil

command = "python3.9 /home/zaki/Desktop/Projects/PlatoonMigrate/static_deployment.py"
args_names = ["users","moving_workers","batch","Solve_Method","priorities"]

users = 50
Moving_Workers = [0]
association_range = 100
perception_range = 50
Solve_Method_List = ["DELAY_PERCEPTION","DELAY_PERCEPTION_QUALITY","Delay_Perception_Quality_utilitycluster"]
priorities_List  = ["perception_first"]
perception_limit_list = ["[5_6]"]
quality_limit_list    = ["[1_2]","[2_3]"]
quality_memory_list    = [20]
batch_size = 1
inner_size = 10
experiment_name = "association-range-cluster-20"
trajectories = "RoundPostive-small-0.5"


def delete_folder_except_for_random(folder_path):
    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('_Random_integers_1_10.txt'):
            pass
        else:
            os.remove(cleanupFile)


def prepare_command_foldername(command,user,w,solve_method,system_model,priority,i,perception_limit = perception_limit_list[0],quality_limit = quality_limit_list[0],quality_memory = quality_memory_list[0],association_range = association_range):
    command += " --" + "experiment_name" + " " + str(experiment_name)
    command += " --" + "trajectories" + " " + str(trajectories)
    command += " --" + "users" + " " + str(user)
    command += " --" + "moving_workers"+ " " + str(w)
    command += " --" + "Solve_Method"+ " "  + str(solve_method)
    command += " --" + "System_Model"+ " "  + str(system_model)
    command += " --" + "priorities" + " " + str(priority)
    command += " --" + "batch" + " " + " [A_" + str(i)+"]"
    command += " --" + "perception_limit" + " " + str(perception_limit)
    command += " --" + "quality_limit" + " " + str(quality_limit)
    command += " --" + "quality_memory" + " " + str(quality_memory)
    command += " --" + "association_range" + " " + str(association_range)

    folder_name = "("+str(solve_method)+")"+"("+str(priority)+")"
    return command, folder_name


for w in tqdm(Moving_Workers):
    print("---------------" + "user:"+str(users), "moving_workers:"+str(w) , "association_range:" + str(association_range)+"---------------")
    for i in range(0,inner_size+1):
        print("---------------" + "[A_" + str(i)+"]"+"---------------")
        commadnd_str, folder_name =  prepare_command_foldername(command,users,w,Solve_Method_List[0],"NO_OFFLOADING",priorities_List[0],i,perception_limit_list[0],association_range = association_range)      
        print("No Offloading")
        process = subprocess.run(commadnd_str, shell=True)
        delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                        + "/" + "[[]A_"+str(i)+"[]]"\
                                        + "/" + folder_name)


        commadnd_str, folder_name =  prepare_command_foldername(command,users,w,Solve_Method_List[0],"AD_HOC",priorities_List[0],i,perception_limit_list[0],association_range = association_range)               
        print("Ad-Hoc")
        process = subprocess.run(commadnd_str, shell=True)
        delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                        + "/" + "[[]A_"+str(i)+"[]]"\
                                        + "/" + folder_name)


        for solve_method in Solve_Method_List:
            if solve_method == "DELAY_PERCEPTION":
                for perception_limit in perception_limit_list:
                    commadnd_str, folder_name =  prepare_command_foldername(command,users,w,solve_method,"ONE_LEVEL_OFFLOADING",priorities_List[0],i,perception_limit,association_range = association_range)              
                    print(folder_name)
                    process = subprocess.run(commadnd_str, shell=True)
                    delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                                  + "/" + "[[]A_"+str(i)+"[]]"\
                                                  + "/" + folder_name)

            elif solve_method == "DELAY_PERCEPTION_QUALITY":
                for perception_limit in perception_limit_list:
                    for quality_memory in quality_memory_list:
                        
                        commadnd_str, folder_name =  prepare_command_foldername(command,users,w,solve_method,"ONE_LEVEL_OFFLOADING",priorities_List[0],i,perception_limit,quality_limit_list[0],quality_memory,association_range = association_range)           
                        print(folder_name)
                        process = subprocess.run(commadnd_str, shell=True)
                        delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                                    + "/" + "[[]A_"+str(i)+"[]]"\
                                                    + "/" + folder_name)

            elif solve_method == "DELAY_PERCEPTION_QUALITY_IN1OBJ":
                for quality_limit in quality_limit_list:
                    for quality_memory in quality_memory_list:
                        commadnd_str, folder_name =  prepare_command_foldername(command,users,w,solve_method,"ONE_LEVEL_OFFLOADING",priorities_List[0],i,perception_limit_list[0],quality_limit,quality_memory,association_range = association_range)            
                        print(folder_name)
                        process = subprocess.run(commadnd_str, shell=True)
                        delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                                    + "/" + "[[]A_"+str(i)+"[]]"\
                                                    + "/" + folder_name)

            else:
                commadnd_str, folder_name =  prepare_command_foldername(command,users,w,solve_method,"ONE_LEVEL_OFFLOADING","None",i,association_range = association_range)            
                print(folder_name)
                process = subprocess.run(commadnd_str, shell=True)
                delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                                + "/" + "[[]A_"+str(i)+"[]]"\
                                                + "/" + folder_name)