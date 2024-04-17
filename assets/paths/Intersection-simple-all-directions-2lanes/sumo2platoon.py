import xml.etree.ElementTree as ET
from tqdm import tqdm
import math
import pandas as pd 

paths_dir = "/home/zaki/Desktop/Projects/PlatoonMigrate/assets/paths/Intersection-simple-all-directions-2lanes/out/"
tree = ET.parse('/home/zaki/Desktop/Projects/PlatoonMigrate/assets/paths/Intersection-simple-all-directions-2lanes/sumoTrace.xml')


timesteps = tree.getroot()
vehicles = {}
i = 0
for t in tqdm(timesteps):
    time = t.attrib["time"]
    for v in t:
        if v.attrib["id"][0] == "p":
            id = str(float(v.attrib["id"].split("s")[2]))
            key = "pass"+"__"+id
        else:
            id = str(float(v.attrib["id"].split("s")[1]))
            key = "bus"+"__"+id
        if key not in vehicles.keys():
            vehicles[key] = []
        vehicles[key].append({
            "time": time,
            "angle":math.radians(float(v.attrib["angle"])),
            "x":    v.attrib["x"],
            "y":    v.attrib["y"],
            "speed":v.attrib["speed"],
            "type": v.attrib["type"]
        })

i=0
for k,v in vehicles.items():
    if "bus" in k:
        pd.DataFrame(vehicles[k]).to_csv(paths_dir + "worker/bus__"+(str(i))+".csv",index=False,header=False,sep="\t")
    elif "pass" in k:
        pd.DataFrame(vehicles[k]).to_csv(paths_dir + "user/pass__"+(str(i))+".csv",index=False,header=False,sep="\t")
    i+=1