import matplotlib.pyplot as plt
from entities.vehicle import vehicle
from entities.worker    import worker
from assets    import services
from assets    import static_evenly_distributed
from src import controller

vehicles = [] 
v_1 = vehicle(id=1)
v_1.set_service(services.Intersection_Safety)
v_1.set_input_file("input\\1702log.csv")
vehicles.append(v_1)

v_2 = vehicle(id=2)
v_2.set_service(services.Infotainmnet)
v_2.set_input_file("input\\4654log.csv")
vehicles.append(v_2)

workers = static_evenly_distributed.add_workers_evenly_distributed(MAX_X_Y = 16000, CLOUDLET_COVERAGE = 1000)

#for w in workers:
#    plt.scatter(w.x,w.y)
#plt.show()


controller.run_simulation(vehicles,workers,minutes = 10)