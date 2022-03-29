from entities.service import service

Intersection_Safety = service(
                                service_name = "Intersection Safety"
                                ,ram = 64
                                ,deadline =  0.05*1000#ms
                                ,message_size = 1800#bit
                                ,computation_intensity = 42000#cycle/bit
                                ,freq = 20#1000.0/20.0#ms/message 
                                ,mig_file_size = 2.5/8 #Mbit
                                ,weight=0.88
                            )


Parking              = service(
                                service_name = "Parking",
                                ram = 64,
                                deadline =  0.1*1000,
                                message_size = 1200,
                                computation_intensity = 80000,
                                freq = 1, #1000.0/1, 
                                mig_file_size =  4.2/8,
                                weight=0.5
                            )




Platoon              = service(
                                service_name = "Platoon",
                                ram = 64,
                                deadline = 0.5*1000,
                                message_size = 4800,
                                computation_intensity = 88000,
                                freq = 2,#1000.0/2, 
                                mig_file_size =  4.8/8 ,
                                weight=0.6
                            )



"""
Infotainmnet              = service(
                                    service_name = "Infotainmnet",
                                    ram = 500,
                                    deadline = 2*1000,
                                    message_size = 24000,
                                    computation_intensity = 66000,
                                    freq = 0.2,#1000.0/0.2,
                                    mig_file_size = 5.3/8 ,
                                    weight=0.3
                            )
"""


Image              = service(
                                service_name = "Image",
                                ram = 64,
                                deadline = 0.6*1000,#ms
                                message_size = 20*1024*8,#bit
                                computation_intensity = 1e9,
                                freq = 1,#1000.0/2, 
                                mig_file_size =  4.8/8 ,#Mbit
                                weight=0.6
                            )



PointCloud         = service(
                                service_name = "PointCloud",
                                ram = 64,
                                deadline = 0.6*1000,#ms
                                message_size = 400*1024*8,#bit
                                computation_intensity = 2e8,
                                freq = 1,#1000.0/2, 
                                mig_file_size =  4.8/8 ,#Mbit
                                weight=0.6
                            )

