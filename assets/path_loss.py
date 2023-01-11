from numpy import random
import math

from entities.user import user
from entities.worker import worker
from src.logger import logger
from assets import delays
from .helpers import intersections
from entities.type import Worker_Type


def _geometric_locater(u:user,w:worker):
    intersection_center = (500.00,550.00)
    lane_right_up_y   = 560
    lane_right_down_y = 540

    lane_left_up_y   = 560
    lane_left_down_y = 540
    
    lane_top_right_x  = 510
    lane_top_left_x   = 490

    lane_bottom_right_x  = 510
    lane_bottom_left_x   = 490
    
    street_width = 20
    
    lanes = []
    dist_to_wall_list = []#only work with user as transmiter
    for v in [u,w]:
        x = 1
        y = 2
        lane = "center"
        dist_to_wall = 1
        if v.x > 510:
            lane = "right"
            dist_to_wall = min(abs(v.y - 560)   , abs(v.y - 540))
        if v.x < 490:
            lane = "left"
            dist_to_wall = min(abs(v.y - 560)   , abs(v.y - 540))


        if v.y > 560:
            lane = "up"
            dist_to_wall = min(abs(v.x - 510)   , abs(v.x - 490))
        if v.y <540:
            lane = "down"
            dist_to_wall = min(abs(v.x - 510)   , abs(v.x - 490))

        lanes.append(lane)
        dist_to_wall_list.append(dist_to_wall)

    if lanes[0] != lanes[1] and lanes[0] != "center" and lanes[1] != "center":
        dist_transmit = delays.dist_between_device_to_point(u,intersection_center)
        dist_reciever = delays.dist_between_device_to_point(w,intersection_center)
        NLoS_loss = _NLoS_path_loss_dual_slope(dist_reciever,dist_transmit,street_width,dist_to_wall_list[0])
        return True,NLoS_loss

    return False, 0

def _path_loss_dual_slope(u:user,w:worker,users:list[user],workers:list[worker]):
    d = delays.dist_between_2_devices(u,w)
    if (is_OLoS(u,w,users,workers)):
        p_ref = 72.3
        n1 = 1.93
        d0 = 10
        x_sigma = random.normal(loc=0, scale=6.675) #mean(loc) and standard deviation (scale) #https://www.w3schools.com/python/numpy/numpy_random_normal.asp
        n2 = 2.74
    else:
        p_ref = 63.9
        n1 = 1.81
        d0 = 10
        x_sigma = random.normal(loc=0, scale=4.15) #mean(loc) and standard deviation (scale) #https://www.w3schools.com/python/numpy/numpy_random_normal.asp
        n2 = 2.85

    d_break = 104
    if d>0:
        if d < d_break:
            result = p_ref + 10*n1*math.log10(d/d0) + x_sigma
        else:
            result = p_ref + 10*n1*math.log10(d_break/d0) + 10*n2*math.log10(d/d_break)  + x_sigma
    else:
        try:
            d = 0.1
            if d < d_break:
                result = p_ref + 10*n1*math.log10(d/d0) + x_sigma
            else:
                result = p_ref + 10*n1*math.log10(d_break/d0) + 10*n2*math.log10(d/d_break)  + x_sigma
        except Exception as e:
            print(str(e)  +"  " + str(d))

    return result

def _NLoS_path_loss_dual_slope(dr , dt  ,wr  ,xt ):
    """
    - 𝑑𝑟/𝑑𝑡 are distance of TX/RX to intersection center
    - 𝑤𝑟 is width of RX street
    - 𝑥𝑡 is distance of TX to the wall
    """
    p_ref = 72.3
    wavelength = 0.0536 #𝜆 =0.0536m 
    d_break = 104
    if dr < d_break:
        result = p_ref + 3.75 + 10*math.log10(((dt**(0.957))/((xt*wr)**(0.81)))*(4*math.pi*dr/wavelength)) 
    else:
        result = p_ref + 3.75 + 10*math.log10(((dt**(0.957))/((xt*wr)**(0.81)))*(4*math.pi*(dr**2)/(wavelength*d_break))) 
    return result






def log_path_loss(users:list[user],workers:list[worker],sim):
    for u in users:
        w = workers[u.worker_associated]
        if u.worker_associated!=-1:
            path_loss = get_path_loss(u,w,users,workers)
            recieved_signal = 20- path_loss
            u.add_path_loss(recieved_signal)
            """
                check if the recieved signal is less than the 
                threshold of the reciever at the antena
            """
            ##rssi = 20-path_loss.get_path_loss(u,w,users,workers)
            if recieved_signal < -60:
                u.add_packet_dropped()
            else:
                u.add_packet_succed()




def get_path_loss(u:user,w:worker,users:list[user],workers:list[worker]):
    is_NLoS, path_loss = _geometric_locater(u,w)
    if not is_NLoS:
        path_loss = _path_loss_dual_slope(u,w,users,workers)
    return path_loss

def is_NLoS(u:user,w:worker):
    is_NLoS, _ = _geometric_locater(u,w)
    return is_NLoS




def is_OLoS(u:user,w:worker,users:list[user],workers:list[worker]):
    if w.Worker_Type == Worker_Type.static:
        return False
    line_of_communication = ((u.x, u.y), (w.x, w.y))
    for uu in users:
        if uu.id != u.id:
            is_intersect = intersections.line_rectangle_intersections(line_of_communication,uu.rectangualr_car_size_sympy)
            if is_intersect:
                #_draw(line_of_communication,uu.rectangualr_car_size_sympy)
                return True

    for ww in workers:
        if ww.id != w.id and ww.rectangualr_car_size_sympy!= None:
            is_intersect = intersections.line_rectangle_intersections(line_of_communication,ww.rectangualr_car_size_sympy)
            if is_intersect:
                #_draw(line_of_communication,ww.rectangualr_car_size_sympy)
                return True
    
    return False



def _draw(line,rect):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (684,684), (128, 128, 128))
    draw = ImageDraw.Draw(im)
    draw.line((line[0][0], line[0][1], line[1][0], line[1][1]), fill=(255,0,0), width=5)
    draw.polygon([(rect[0][0], rect[0][1]), (rect[1][0], rect[1][1]), (rect[2][0], rect[2][1]), (rect[3][0], rect[3][1])], fill=(0, 0, 225), outline=(0, 0, 225))
    im.show()
    return