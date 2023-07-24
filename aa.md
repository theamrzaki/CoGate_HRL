(all entropy in all directions), (reward for good delay), (hetero sensors and comp reqs)



#------------notes-----------------#
(all entropy in all directions)
    |--> to increase the RoI 
         and to follow our story line 

(reward for good delay)
    |--> to try and get the placement with 
         the lowest possible delay

(hetero sensors and comp reqs)
    |--> produced good difference of about 10 & 11%
         with lower delay of 50 & 60% 
         and lower number of users per worker 132 & 158% 

         
#------------python----------------#
###
assets
###
    random.py 
        |--> support more vehicles at the same time 
             (generate bigger random files)

    delays.py
        |--> total entropy
             in all directions (for now can be limited to 3 directions while one with a certain knowledge)
        |--> cover all 4 directions 

    services.py 
        |--> not used now as it gets overriden in the controller



###
entities
###
    user.py
        |--> cover cases of 
                -right 
                -left
                -right and left


###
src
###
    Delay_Percpetion_Quality_utility_peer_2_GA.py
        |--> added reward for getting good delay 
        |--> changed weights 


    Perception_only.py 
        |--> compute users_with_no_worker_percentage


controller.py 
    |--> multiple perception ranges 
            -small (small comp req)
            -large (high comp req)
