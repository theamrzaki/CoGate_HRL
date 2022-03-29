import matplotlib.pyplot as plt
from entities.user import user
from entities.worker    import worker
from assets    import services
from assets    import static_evenly_distributed
from src.controller import simulation

users = [] 
u_1 = user(id=1,upBW=150,downBW=150)
u_1.set_service(services.Image)
u_1.set_input_file("input\\1702log.csv")
users.append(u_1)

u_2 = user(id=2,upBW=150,downBW=150)
u_2.set_service(services.Image)
u_2.set_input_file("input\\1702log.csv")
users.append(u_2)

u_3 = user(id=3,upBW=150,downBW=150)
u_3.set_service(services.Image)
u_3.set_input_file("input\\1702log.csv")
users.append(u_3)


u_4 = user(id=4,upBW=150,downBW=150)
u_4.set_service(services.Image)
u_4.set_input_file("input\\1702log.csv")
users.append(u_4)

workers = static_evenly_distributed.add_workers_evenly_distributed(MAX_X_Y = 16000, CLOUDLET_COVERAGE = 1000)


sim = simulation(
    users = users,
    workers = workers,
    minutes = 10,
    sim_name = "no-mig-with-divide",
    batch = "A[1]",
    migrate = False
)
sim.run_simulation()
sim.print_stats()
