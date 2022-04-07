from tqdm import tqdm
import subprocess

command = "python3.9 /home/zaki/Desktop/Projects/PlatoonMigrate/static_deployment.py"
args_names = ["users"]

users = [110]

def prepare_command(command,args_names,user):
    command += " --" + args_names[0] + " " + str(user)
    return command

for u in tqdm(users):
    print("user:"+str(u))
    commadnd_str =  prepare_command(command,args_names,u)      
    process = subprocess.run(commadnd_str, shell=True)

