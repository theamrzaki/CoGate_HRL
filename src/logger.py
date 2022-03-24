from entities.user import user
from entities.worker import worker

class logger():
    def __init__(self,sim) -> None:
        self.sim = sim
        self.total_number_of_migs = 0

    def migration(self,user:user,selected_worker:int,mig_type):
        sec = self.sim.simulation_sec
        with open(self.sim.sim_folder+'/'+'migrate.csv', 'a') as fd:
            fd.write('sec:'+str(sec)+' ,user:'+str(user.id)+ " ," + str(mig_type) + " ,worker:" + str(selected_worker)+ "\n")

    def migration_per_user(self):
        for u in self.sim.users:
            with open(self.sim.sim_folder+'/'+str(u.id)+'-migrate.csv', 'a') as fd:
                for v in u.visited_nodes:
                    fd.write("sec:"+str(v[0]) + " ,node:" +str(v[1]) + "\n")

    def out(self):
        self._print_out_migrations()
        self._print_results()

    def _print_out_migrations(self):
        with open(self.sim.sim_folder+'/'+'out.txt', 'a') as fd:
            fd.write("---------migrations---------"+ "\n")
            total_number_of_migs = 0
            for u in self.sim.users:
                fd.write("user:" + str(u.id) + " migrations:" + str(u.get_num_migrations())+ "\n")
                self.total_number_of_migs += u.get_num_migrations()
            fd.write("total number of migrations:"+str(total_number_of_migs) + "\n")


    def _print_results(self):
        with open(self.sim.sim_folder+'/'+'out.csv', 'a') as fd:
            fd.write("user:"+str(len(self.sim.users))+","+" migrations:"+str(self.total_number_of_migs))