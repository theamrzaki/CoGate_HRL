from .type import type

class device:

    #node pref
    upBW = 0
    downBW = 0

    #x,y,dir,speed
    x=0
    y=0
    dir=0
    speed=0

    def __init__(self,id,type):
        self.id = id
        self.name = str(id) +"_"+type.name
        self.type = type

    def update_x_y(self,x,y):
        self.x = x
        self.y = y

    def update_x_y_dir_speed(self,x,y,dir,speed):
        self.x = x
        self.y = y
        self.dir = dir
        self.speed = speed