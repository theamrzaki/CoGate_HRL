import matplotlib.pyplot as plt
from entities.user import user
from entities.worker    import worker
from assets    import services
from assets    import static_evenly_distributed
from src.controller import simulation

users = [] 
u_1 = user(id=1,upBW=150,downBW=150)
u_1.set_service(services.Intersection_Safety)
u_1.set_input_file("input\\1702log.csv")
users.append(u_1)

u_2 = user(id=2,upBW=150,downBW=150)
u_2.set_service(services.Platoon)
u_2.set_input_file("input\\4654log.csv")
users.append(u_2)


u_3 = user(id=3,upBW=150,downBW=150)
u_3.set_service(services.Parking)
u_3.set_input_file("input\\1708log.csv")
users.append(u_3)

workers = static_evenly_distributed.add_workers_evenly_distributed(MAX_X_Y = 16000, CLOUDLET_COVERAGE = 1000)


sim = simulation(
    users = users,
    workers = workers,
    minutes = 10,
    sim_name = "migrate",
    batch = "A[1]",
    migrate = True
)
sim.run_simulation()
sim.print_stats()
