import pandas as pd
from .type import type
from assets.helpers import directions

class vehicle:
    def __init__(self,id,type,upBw,downBW):
        self.id = id
        self.name = str(id) +"_"+type.name
        self.type = type
        
        #node pref
        self.upBW = upBw  #Mbps
        self.downBW = downBW  #Mbps

        #x,y,dir,speed
        self.x_list=[]
        self.y_list=[]
        self.dir_list=[]
        self.speed_list=[]
        self.x=0  #meters
        self.y=0  #meters
        self.x_prev = 0  #meters
        self.y_prev = 0  #meters
        self.dir=0
        self.speed=0  #m/s
        self.speed_prev=0  #m/s
        self.x_visted = []
        self.y_visted = []
        self.time_step = 0
        
        self.worker_associated = -1

    def update_x_y(self,x,y):
        self.x = x
        self.y = y

    def update_x_y_dir_speed(self):
        if self.time_step < len(self.x_list):
            self.x = self.x_list[self.time_step]
            self.y = self.y_list[self.time_step]
            self.x_prev = self.x_list[self.time_step-1 if self.time_step!=0 else 0]
            self.y_prev = self.y_list[self.time_step-1 if self.time_step!=0 else 0]
            self.dir = self.dir_list[self.time_step]
            self.speed = self.speed_list[self.time_step]
            self.speed_prev = self.speed_list[self.time_step-1 if self.time_step!=0 else 0]
            self.x_visted.append(self.x)
            self.y_visted.append(self.y)
            self.time_step += 1

    def set_input_file(self,input_file):
        data = pd.read_csv(input_file,header=None,delimiter="\t")
        cols = ["time","direction","x","y","speed"]
        data.columns = cols
        self.x_list=data["x"].to_list()
        self.y_list=data["y"].to_list()
        self.x_y  = zip(self.x_list,self.y_list)
        self.dir_list=[directions.convertDirection(float(d)) for d in data["direction"].to_list()]
        self.speed_list=data["speed"].to_list()
        self.update_x_y_dir_speed()