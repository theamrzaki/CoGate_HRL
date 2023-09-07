BOLD_BLACK='\033[1;32m'       # Black
END_COLOR='\033[0m'

SIM_TIME=30
SUMO_HOME=/usr/share/sumo/

#Generate a White passenger car every 1 second
USER_PARAMS=-e $(SIM_TIME) -p 0.3 --vehicle-class passenger --trip-attributes="color=\"255,255,255\" departLane=\"best\""
#Generate a worker every 30 seconds that has acceleration 0.8 m/s^2
WORKER_PARAMS=-e $(SIM_TIME) -p 100 --vehicle-class bus --trip-attributes="color=\"179,223,183\""

all: trips trace

trace:
	@echo "\033[34m Creating a SUMO trace \033[0m"
	sumo -c sim.sumocfg --fcd-output sumoTrace.xml

	@echo "\033[92m Exporting to ns-2 trace \033[0m"
	$(SUMO_HOME)/tools/traceExporter.py --fcd-input sumoTrace.xml --ns2mobility-output ns2mobility.tcl

trips:

	@echo "\033[92m Making Trips \033[0m"

	python3 $(SUMO_HOME)/tools/randomTrips.py -n map.net.xml -r user_routes.rou.xml --flows 60 --jtrrouter -o user_trips.xml -p 10 $(USER_PARAMS)
	python3 $(SUMO_HOME)/tools/randomTrips.py -n map.net.xml -r worker_routes.rou.xml --flows 1 --jtrrouter  -o worker_trips.xml $(WORKER_PARAMS)
	
	jtrrouter --route-files=user_trips.xml  --turn-ratio-files=edge_relation.xml --net-file=map.net.xml \
  --output-file=user_routes.rou.xml --begin 0 --end 60

	@echo "\033[92m Creating unique IDs in route files \033[0m"

	sed -i "s/vehicle id=\"/vehicle id=\"bus/g" worker_routes.rou.xml
	sed -i "s/vehicle id=\"/vehicle id=\"pass/g" user_routes.rou.xml

buildmap:
	netconvert --node-files=nodes.nod.xml --edge-files=edges.edg.xml --output-file=map.net.xml

osm:
	netconvert  --osm-files map.osm -o map.net.xml

sim:
	sumo-gui sim.sumocfg

clean:
	rm -f sumoTrace.xml ns2mobility.tcl
	rm -f *.rou.xml *.rou.alt.xml *trips.xml
