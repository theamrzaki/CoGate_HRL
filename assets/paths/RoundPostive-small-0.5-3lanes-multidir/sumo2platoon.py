import shutil
import os
import xml.etree.ElementTree as ET
from tqdm import tqdm
import math
import pandas as pd 

paths_dir = "/home/zaki/Desktop/Projects/PlatoonMigrate/assets/paths/RoundPostive-small-0.5-3lanes-multidir/out/"
tree = ET.parse('/home/zaki/Desktop/Projects/PlatoonMigrate/assets/paths/RoundPostive-small-0.5-3lanes-multidir/sumoTrace.xml')

shutil.rmtree(paths_dir + "user/",ignore_errors=True)
shutil.rmtree(paths_dir + "worker/",ignore_errors=True)

os.makedirs(paths_dir + "user")
os.makedirs(paths_dir + "worker")
timesteps = tree.getroot()
vehicles = {}
for t in tqdm(timesteps):
    time = t.attrib["time"]
    for v in t:
        if v.attrib["id"] not in vehicles.keys():
            vehicles[v.attrib["id"]] = []
        vehicles[v.attrib["id"]].append({
            "time": time,
            "angle":math.radians(float(v.attrib["angle"])),
            "x":    v.attrib["x"],
            "y":    v.attrib["y"],
            "speed":v.attrib["speed"],
            "type": v.attrib["type"]
        })

for k,v in vehicles.items():
    if "bus" in k:
        pd.DataFrame(vehicles[k]).to_csv(paths_dir + "worker/"+k.replace("bus","bus__")+".csv",index=False,header=False,sep="\t")
    elif "pass" in k:
        pd.DataFrame(vehicles[k]).to_csv(paths_dir + "user/"+k.replace("pass","pass__")+".csv",index=False,header=False,sep="\t")
