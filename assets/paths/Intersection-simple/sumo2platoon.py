import xml.etree.ElementTree as ET
from tqdm import tqdm
import math
import pandas as pd 

paths_dir = "/home/zaki/Desktop/Projects/PlatoonMigrate/assets/paths/Intersection-simple/out/"
tree = ET.parse('/home/zaki/Desktop/Projects/PlatoonMigrate/assets/paths/Intersection-simple/sumoTrace.xml')


timesteps = tree.getroot()
vehicles = {}
for t in tqdm(timesteps):
    time = t.attrib["time"]
    for v in t:
        if v.attrib["id"][0] == "p":
            id = str(int(float(v.attrib["id"].split("s")[2])))
            key = "pass"+"__"+id
        else:
            id = str(int(float(v.attrib["id"].split("s")[1])))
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

for k,v in vehicles.items():
    if "bus" in k:
        pd.DataFrame(vehicles[k]).to_csv(paths_dir + "worker/"+k+".csv",index=False,header=False,sep="\t")
    elif "pass" in k:
        pd.DataFrame(vehicles[k]).to_csv(paths_dir + "user/"+k+".csv",index=False,header=False,sep="\t")
