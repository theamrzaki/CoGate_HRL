#https://www.youtube.com/watch?v=uzTlbdbuXZU
#https://or.stackexchange.com/questions/7483/how-to-retrieve-the-variables-value-in-docplex

import numpy as np
cost = np.random.randint(1,20,(4,4))

from docplex.mp.model import Model

assignmnet_model = Model('Assignment')

x = assignmnet_model.binary_var_matrix(cost.shape[0],
                                       cost.shape[1],
                                       name="x")



assignmnet_model.add_constraints((sum(x[i,j] for i in range(cost.shape[0])) <= 1
                                  for j in range(cost.shape[1])),
                                  names = 'work_load')



assignmnet_model.add_constraints((sum(x[i,j] for i in range(cost.shape[1])) == 1
                                  for j in range(cost.shape[1])),
                                  names = 'task_completion')


obj_fn = sum(cost[i,j]*x[i,j] for i in range(cost.shape[0]) for j in range(cost.shape[1]))


assignmnet_model.set_objective('min',obj_fn)

assignmnet_model.print_information()

print(assignmnet_model.export_as_lp_string())



#a = assignmnet_model.getValue(x[0][0]);

aa = assignmnet_model.solve()

assignmnet_model.print_solution()

for i in range(cost.shape[0]):
    for j in range(cost.shape[1]):
        print("x["+str(i)+"]["+str(j)+"]",x[(i,j)].solution_value)