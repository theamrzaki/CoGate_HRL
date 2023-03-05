import xml.etree.ElementTree as ET

rate = "1.3"


def get_avg(list):
  if len(list)>=1:
    return sum(list) / len(list)
  else:
    return 0.0

density = []
tree = ET.parse('/home/zaki/Desktop/Projects/PlatoonMigrate/assets/paths/RoundPostive-small-1.3/aggregates.xml')
root = tree.getroot()
lanes = root.findall(".//lane")
for child in lanes:
  try:
    density.append(float(child.attrib["density"]))
  except:
    pass

print("avg density of rate " +str(rate)+ " is: "+ str(get_avg(density)))
print("max density of rate " +str(rate)+ " is: "+ str(max(density)))