
#https://pysource.com/2021/10/29/kalman-filter-predict-the-trajectory-of-an-object/
import cv2
import numpy as np


class KalmanFilter_old:
    kf = cv2.KalmanFilter(4, 2)
    kf.measurementMatrix = np.array([[1, 0, 0, 0], [0, 1, 0, 0]], np.float32)
    kf.transitionMatrix = np.array([[1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0], [0, 0, 0, 1]], np.float32)
    #kf.processNoiseCov = np.array([[1, 0, 0, 0],
    #                                [0, 1, 0, 0],
    #                                [0, 0, 1, 0],
    #                                [0, 0, 0, 1]], np.float32) * 0.01
    #kf.errorCovPost = np.array([[10000, 0], [0, 10000]], np.float32)                  # P._k|k  KF state var
    ##x_std_meas = 2.5
    kf.measurementNoiseCov = np.array([[1/20, 0], [0, 1/20]], np.float32)
    def predict(self, coordX, coordY):
        ''' This function estimates the position of the object'''
        measured = np.array([[np.float32(coordX)], [np.float32(coordY)]])
        self.kf.correct(measured)
        predicted = self.kf.predict()
        x, y = int(predicted[0]), int(predicted[1])
        return x, y

"""
https://stackoverflow.com/a/58918071
state vector is 
x = [px py vx vy]

https://github.com/opencv/opencv/blob/master/samples/python/kalman.py
param names
"""
