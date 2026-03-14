import cv2
import numpy as np
video=cv2.VideoCapture(0) 
while   True:
    #METODO READ PARA LA LECTURA DE LAS IMAGENES DADOS POR EL OBJETO LLAMADO video
    ret,frame1=video.read()
    #RGB-GRISES 
   # frame=cv2.cvtColor(frame1)
    bordes = cv2.Canny(frame1,0,255)
    _,cnts,_=cv2.findContours(bordes,cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(frame1,cnts,-1,(0,0,255),1)
    cv2.imshow('BORDES',bordes)
    cv2.imshow('original',frame1)
    k=cv2.waitKey(1)&0xFF
    if(k==ord('p')):
        print('ACABO EL PROGRAMA')
        break
video.release()
cv2.destroyAllWindows()  