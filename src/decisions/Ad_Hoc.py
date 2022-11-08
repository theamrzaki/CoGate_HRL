import numpy as np
from docplex.mp.model import Model

from entities.type import Worker_Type,Constraints
from entities.user import user
from entities.worker import worker
from assets import delays
from src.decisions import filters
from assets.helpers import converters,vehicle_in_worker


def optimization_problem(users:list[user],dist_matrix,sim):
    assignmnet_model = Model('Assignment')

    users_shape   = dist_matrix.shape[0]

    x = assignmnet_model.binary_var_matrix(users_shape,
                                           users_shape,
                                           name="x")

    result = np.full(shape=(users_shape,users_shape),fill_value=-1)
    selected_users = np.full(shape=(users_shape),fill_value=-1)
    selected_users = selected_users.astype(int)

    #--------one-to-one (must)--------------#
    ####--offloaded to at least one
    assignmnet_model.add_constraints((sum(x[i,j] for j in range(users_shape)) >= 1
                                    for i in range(users_shape)),
                                    names = 'one-to-one')
    
    #--------one-to-one (must)--------------#
    #--each user only recieves to one
    #assignmnet_model.add_constraints((sum(x[j,i] for j in range(users_shape)) <= 1
    #                                for i in range(users_shape)),
    #                                names = 'one-to-one')

    #-----communication range constraint-------#
    if Constraints.range in sim.constraints:
        for i,u in enumerate(users):
            for j,uu in enumerate(users):
                    assignmnet_model.add_constraint(x[i,j]*delays.dist_between_2_devices(u,uu) <= sim.comm_range_moving/2 )
    

    obj_fn = sum(dist_matrix[i,j]*x[i,j] for i in range(users_shape) for j in range(users_shape))
    assignmnet_model.set_objective('max',obj_fn)
    
    solution = assignmnet_model.solve()
    #print(solution)
    for i in range(users_shape):
        for j in range(users_shape):
            result[i][j] = x[(i,j)].solution_value
    
    for i in range(users_shape):
        try:
            selected_users[i] = np.where(result[i]==1)[0][0]
        except: #if not found #TODO we can find a better condition
            selected_users[i] = -1

    return selected_users

def get_dist_matrix(users:list[user]):
    dist_matrix = [ [0.0]*len(users) for i in users]

    for i,u in enumerate(users):
        for j,uu in enumerate(users):
            dist = delays.dist_between_2_devices(u,uu)
            dist_matrix[i][j] = dist
    
    return np.array(dist_matrix)

def solve(users:list[user],sim):
    selected_users_dict = {}
    
    dist_matrix = get_dist_matrix(users)
    selected_users = optimization_problem(users,dist_matrix,sim)
    
    for i,u in enumerate(users):
        selected_users_dict[u] = selected_users[i]
        
    return selected_users_dict
