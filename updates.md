(starting_assignment), (cleaning and some fixes), (apply kalman filter)




#-------------notes------------#
(starting_assignment)
    |--> use GO as a starting assignment 
         to guide the FCS

(cleaning and some fixes)
    |--> removed unneeded code and functions 
    |--> fixed condition when add (by removing it)


(apply kalman filter)
    |--> and made it per user 
    |--> so when same --> use the aggregated value 
    |--> else --> no_offloading value (30)




#-------------python------------#
delays.py 
    |--> work with true masks 
         (take kalman filter into considertation)

user.py 
    |--> consider kalmna filter 
             - if same as --> take the value 
             - else --> 30 (no offloading)

    |--> fix conidtyion when add 

workers.py 
    |--> remove the hyper params 
         




algorithms.py
    |--> work with more confident alpha (0.2)
    |--> work with starting assignment 
            - using greedy offload
            
qmkp.py 
    |--> pass on the starting assignment 

Delay_Percpeiton_Quality_utility_fcs.py 
    |--> pass on the starting assignment 
    |--> solve()
            |--> format the starting assignment 

Delay_Perception.py 
Percpeiotn_Only.py 
    |--> pass on the intermediate vars to be used as 
         starting assignment (however not used for the case of Perception_only as
          a new file was creaed specifically to handle this)

(++added)
Perception_only_starting.py 
    |--> same as Percpeiotn_Only
         but with more control over if one needs to change the params for the 
         starting assignment 


controller.py 
    |--> clean and rename of functions 
         and remove unneeded functions 
    |--> utilize concept of starting assignmen t

migration.py 
    |--> rename of functions 
    |--> cleaning

sender.py 
    |--> cleaning