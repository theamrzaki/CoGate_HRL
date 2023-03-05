import xml.etree.ElementTree as ET

rate = "1.1"


def get_avg(list):
  if len(list)>=1:
    return sum(list) / len(list)
  else:
    return 0.0

density = []
tree = ET.parse('/home/zaki/Desktop/Projects/PlatoonMigrate/assets/paths/RoundPostive-small-1.1/aggregates.xml')
root = tree.getroot()
lanes = root.findall(".//lane")
for child in lanes:
    density.append(float(child.attrib["density"]))

print("avg density of rate " +str(rate)+ " is: "+ str(get_avg(density)))
print("max density of rate " +str(rate)+ " is: "+ str(max(density)))