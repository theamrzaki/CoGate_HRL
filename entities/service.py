class service:
    service_name = ""
    ram = 0
    deadline = 0
    message_size = 0 #bit
    computation_intensity = 0 #cyle/bit
    freq = 0 #ms/message
    mig_file_size = 0 #Mbit
    weight = 0

    def __init__(self,service_name,
                     ram,deadline,
                     message_size,computation_intensity,freq,mig_file_size,
                     weight):
        self.service_name = service_name
        self.ram = ram
        self.deadline = deadline
        self.message_size = message_size
        self.computation_intensity = computation_intensity 
        self.freq = freq 
        self.mig_file_size = mig_file_size 
        self.weight = weight