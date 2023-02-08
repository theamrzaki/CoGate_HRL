import pandas as pd
from .type import type
from assets.helpers import directions

class vehicle:
    def __init__(self,id,type,upBW_DSRC,upBW_LTE,downBW):
        self.id = id
        self.name = str(id) +"_"+type.name
        self.type = type
        
        #node pref
        self.upBW_DSRC = upBW_DSRC  #Mbps
        self.upBW_LTE = upBW_LTE  #Mbps
        self.downBW = downBW  #Mbps

        #x,y,dir,speed
        self.x_list=[]
        self.y_list=[]
        self.dir_list=[]
        self.speed_list=[]
        self.x=0  #meters
        self.y=0  #meters
        self.dir=0
        self.speed=0  #m/s
        self.x_visted = []
        self.y_visted = []
        self.time_step = 0
        self.start = False

        self.rectangualr_car_size = None
        self.rectangualr_car_size_sympy = None

        self.worker_associated = -1
        self.worker_associated_no_offloading = -1

    def update_x_y(self,x,y):
        self.x = x
        self.y = y

    def update_x_y_dir_speed(self):
        if self.time_step < len(self.x_list):
            if self.time_step >= self.time_index_start:
                self.x = self.x_list[self.time_step]
                self.y = self.y_list[self.time_step]
                self.dir = self.dir_list[self.time_step]
                self.dir_rad = self.dir_rad_list[self.time_step]
                self.dir_rad_anti = self.dir_rad_anti_list[self.time_step]
                self.speed = self.speed_list[self.time_step]
                self.x_visted.append(self.x)
                self.y_visted.append(self.y)
                try:
                    self.real_time_step = self.time_index[self.time_step]
                except:
                    pass
                self.start = True

            self.time_step += 1

    def set_input_file(self,input_file,DQN_Train,minutes):
        data = pd.read_csv(input_file,header=None,delimiter="\t")
        #if DQN_Train:
        #if for case of DQN train 
        #   --> skip the first 5 minutes + 30 seconds and then use the rest for training
        thr = 0
        cols = ["time","direction","x","y","speed","type"]
        data.columns = cols
        self.time_index = data["time"]
        self.time_index_start = int(self.time_index[0])
        self.x_list=[0 for a in range(self.time_index_start)] + (data["x"]).to_list()[thr:]
        self.y_list=[0 for a in range(self.time_index_start)] +(data["y"]).to_list()[thr:]
        self.x_y  = zip(self.x_list,self.y_list)
        self.dir_list=[0 for a in range(self.time_index_start)] +[directions.convertDirection(float(d)) for d in data["direction"].to_list()][thr:]
        self.dir_rad_list = [0 for a in range(self.time_index_start)] +[float(d) for d in data["direction"].to_list()]
        self.dir_rad_anti_list = [0 for a in range(self.time_index_start)] +[self.to_anti(float(d)) for d in data["direction"].to_list()][thr:]
        self.speed_list=[0 for a in range(self.time_index_start)] +data["speed"].to_list()
        self.type_list=[0 for a in range(self.time_index_start)] +data["type"].to_list()
        self.update_x_y_dir_speed()

    def to_anti(self,angle):
        import math
        a = math.degrees(angle)
        new_angle = 360 - a
        return math.radians(new_angle)

    def set_input_file_san(self,input_file,DQN_Train,minutes):
        data = pd.read_csv(input_file,delimiter=",")
        self.x_list=data["latitude"].to_list()
        self.y_list=data["longitude"].to_list()
        self.x_y  = zip(self.x_list,self.y_list)
        self.dir_list=[directions.convertDirection(float(d)) for d in data["angle"].to_list()]
        self.dir_rad_list = [float(d) for d in data["angle"].to_list()]
        self.speed_list=data["speed"].to_list()
        self.update_x_y_dir_speed()