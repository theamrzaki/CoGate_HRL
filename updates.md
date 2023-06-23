(EXPs), (dropped users)




#---------notes------------#
(EXPs)
    with satisfactory results
        -load balancing 
        -lower delay 
        -same/better quality 
        (try to enahcne the quality even more)


(dropped users)
    |--> log dropped users 
         however, 
            -ethier no difference 
            or unsatisfactory results
         can we do better ?
            reason is that all users are allocated 
            according to capacity in both schemes 
            the diff
                in peer scheme 
                they are just connected


#---------python-----------#

random_folders.py 
    |--> support 60 users 


services.py
    |--> work with 4e8


controller.py 
logger.py
    |--> log users_with_no_worker_percentage 
         to log the amount fo dropped users 
         (still doesn't result in satisfactory results)


migration.py
    |--> run_offloading_if_needed()
            log users_with_no_worker_percentage

         log_redundancy_with_perception_intensity()
            simple debugging code (not that imp)


Delay_Perception_Quality_Peer.py
Delay_Perception_Quality.py
    |--> log users_with_no_worker_percentage
    |--> (peer)
            - change number of workers in cluster
            - rounding & assignmnet_model.parameters.emphasis.mip = 2  
                to ease operations 