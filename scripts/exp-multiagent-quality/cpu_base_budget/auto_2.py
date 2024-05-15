from tqdm import tqdm
import subprocess
import os 
import glob 
import shutil


command = "python3.9 /home/zaki/Desktop/Projects/PlatoonMigrate/static_deployment.py"
#command = "/home/zaki/miniconda3/envs/marllib/bin/python /home/zaki/Desktop/Projects/PlatoonMigrate/static_deployment.py"
args_names = ["users","moving_workers","MODEL","Solve_Method","priorities"]

deadline = 0.3
users = 120
Moving_Workers = [0]
association_range = 50
#\Solve_Method_List = ["DELAY_PERCEPTION_QUALITY_UTILITY","DELAY_PERCEPTION","DELAY_PERCEPTION_QUALITY_UTILITY_Balance_budget_lyapnouv_fixed","DELAY_PERCEPTION_QUALITY_UTILITY_VDN"]
Solve_Method_List = ["DELAY_PERCEPTION_QUALITY_UTILITY_VDN"]
priorities_List  = ["perception_first"]
perception_limit_list = ["[5_6]"]
quality_limit_list    = ["[1_2]","[2_3]"]
quality_memory_list    = [5]
MODEL_size = 1
inner_size = 300
cpu_base = 2
experiment_name = "13May-10user-budget-10-20-10-4e8-0.3"
trajectories = "Intersection-simple-all-directions"
clust_modifier_list = [2.5]
model_name_list = [
"14May-Interdata-AgainQMIXNormalBetterMixer-agnetNormal-pendead50-pensingle100-10agents-lyapnouv50-SimpleCPU-54k-4e8-0.3-64batch-200kreplay-10-50-lr1e-333-budget5-8fix-eps0.99987",
"14May-Interdata-AgainQMIXNormalBetterMixer-agnetNormal-pendead50-pensingle100-10agents-lyapnouv50-SimpleCPU-54k-4e8-0.3-128batch-200kreplay-10-50-lr1e-333-budget5-8fix-eps0.99987"
]




def delete_folder_except_for_random(folder_path):
    folder_path = "/home/zaki/Desktop/Projects/PlatoonMigrate/"  + "/sims/"+ folder_path + "/*"
    cleanupFiles = glob.glob(folder_path)
    for cleanupFile in cleanupFiles:
        if cleanupFile.endswith('_Random_integers_1_10.txt'):
            pass
        else:
            os.remove(cleanupFile)


def prepare_command_foldername(command,user,w,solve_method,system_model,priority,i,perception_limit = perception_limit_list[0],quality_limit = quality_limit_list[0],quality_memory = quality_memory_list[0],association_range = association_range,cluster_modifier=2.3,model_name=""):
    command += " --" + "peer_limit" + " " + str(1)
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
    command += " --" + "cpu_base" + " " + str(cpu_base)
    command += " --" + "cluster_modifier" + " " + str(cluster_modifier)
    command += " --" + "deadline" + " " + str(deadline)
    command += " --" + "required_budget" + " " + str(-1)
    command += " --" + "model_name" + " " + str(model_name)

    folder_name = "("+str(solve_method)+")"+"("+str(priority)+")"
    return command, folder_name


for w in tqdm(Moving_Workers):
    print("---------------" + "user:"+str(users), "trajectories:"+str(trajectories) , "association_range:" + str(association_range)+"---------------")
    for i in range(500,500+inner_size+1):
        if len(Solve_Method_List) > 1:
            print("---------------" + "[A_" + str(i)+"]"+"---------------")
            commadnd_str, folder_name =  prepare_command_foldername(command,users,w,Solve_Method_List[0],"NO_OFFLOADING",priorities_List[0],i,perception_limit_list[0],association_range = association_range, model_name="-")      
            print("No Offloading")
            process = subprocess.run(commadnd_str, shell=True)
            delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                            + "/" + "[[]A_"+str(i)+"[]]"\
                                            + "/" + folder_name)




        for solve_method in Solve_Method_List:
                if solve_method == "DELAY_PERCEPTION_QUALITY_UTILITY_VDN":
                    for model in model_name_list:
                        commadnd_str, folder_name =  prepare_command_foldername(command,users,w,solve_method,"ONE_LEVEL_OFFLOADING","None",i,association_range = association_range, model_name=model)            
                        print(folder_name,model)
                        process = subprocess.run(commadnd_str, shell=True)
                        delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                                        + "/" + "[[]A_"+str(i)+"[]]"\
                                                        + "/" + folder_name)
                else:
                        commadnd_str, folder_name =  prepare_command_foldername(command,users,w,solve_method,"ONE_LEVEL_OFFLOADING","None",i,association_range = association_range, model_name="-")            
                        print(folder_name)
                        process = subprocess.run(commadnd_str, shell=True)
                        delete_folder_except_for_random("(U_"+str(users)+")"+"(W_"+str(w)+")"\
                                                        + "/" + "[[]A_"+str(i)+"[]]"\
                                                        + "/" + folder_name)