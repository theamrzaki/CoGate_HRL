(log cluster size), (DRL prelimnary)




#------------notes-----------------#
(log cluster size)
    |--> but not useful as much 
         as differences are somewhat small

(DRL prelimnary)
    |--> simple obj of maximizing quality 
         without any constraints for now 
            - there is training (loss dec, reward inc)
            - not always satisfactory maybe bec of the huge space

         
#------------python----------------#
user.py 
    |--> add metric of cluster size
         (not useful that much)


test/DLO.py
    |--> old version of DLO


Delay_Perception_Quality_utility.py 
    |--> add simple print 
         to know number of users involoved in the 
         optimization

DLO.py 
    |--> prelimnary of DRL work 
            State
                -quality normalized (instead of scaler)
                -room of adding delay and RSU capacity
            
            Action 
                -with -1 to allow for no offloading 

            reward
                -quality 
            
            log error/cost

controller.py
    |--> DRL now works with the new env updates of peer offloading 

logger.py
    |--> cluster size 
    |--> DRL params 
    
sender.py
    |--> log cluster size 

