import cv2
import socketio
import base64
import sys
import random
import time
import threading
import numpy as np

# URL del central (usa el mismo puerto que tu server de Node.js)
CENTRAL_URL = "http://localhost:3001"  # cambia a IP:PUERTO de tu central

dosificador_id = 'Mesa 1' #sys.argv[1] if len(sys.argv) > 1 else "1"
camara_id = 'camara_1' #sys.argv[2] if len(sys.argv) > 2 else "A"

sio = socketio.Client()
camera = cv2.VideoCapture(0)

inicio_x = 0
inicio_y = 0
fin_x = 0
fin_y = 0
fm_1 = 0
fm_2 = 0
fm_3 = 0    

@sio.event
def connect():
    print(f"[{dosificador_id}-{camara_id}] Conectado al central")
    # Si necesitás enviar algo al conectar:
    # sio.emit('mi_evento_identificacion', {"dosificadorId": dosificador_id, "camaraId": camara_id})

@sio.on('eventos.dosificadores.calibrateMatrixBroadcast')
def on_calibrate_matrix(data):
    print(f"[{dosificador_id}-{camara_id}] Recibí calibracion de matriz: {data}")
    for key, value in data.items():
        print(f"  {key}: {value}")

    fm_1 = data["fm_1"]
    fm_2 = data["fm_2"]
    fm_3 = data["fm_3"]

    # dosificadorId: Mesa 1
    # camaraId: camara_1   
    # fm_1: 3
    # fm_2: 3
    # fm_3: 3


    # Filtrás por ID para procesar sólo lo que corresponde
    # if (str(data.get("dosificadorId")) == dosificador_id and
    #     str(data.get("camaraId")) == camara_id):
    #     print(f"[{dosificador_id}-{camara_id}] Recibí calibración: {data}")
    # else:
    #     print(f"[{dosificador_id}-{camara_id}] Ignoré calibración de otro")

@sio.on('eventos.dosificadores.calibrateWindowBroadcast')
def on_calibrate_window(data):
    print(f"[{dosificador_id}-{camara_id}] Recibí calibracion de ventana: {data}")
    for key, value in data.items():
        print(f"  {key}: {value}")
    
    inicio_x = data["inicio_x"]
    fin_x = data["fin_x"]
    inicio_y = data["inicio_y"]
    fin_y = data["fin_y"]


#   dosificadorId: Mesa 1
#   camaraId: camara_1
#   inicio_x: 3
#   fin_x: 3
#   inicio_y: 3
#   fin_y: 3

@sio.on('eventos.dosificadores.requestCalibration')
def on_request_calibration(data):
    print(f"[{dosificador_id}-{camara_id}] Recibí solicitud de calibracion: {data}")

@sio.event
def disconnect():
    print(f"[{dosificador_id}-{camara_id}] Desconectado del central")

def enviar_datos_periodicos():
    print(f"[{dosificador_id}-{camara_id}] Iniciando envío periódico de datos")
    while True:
        imagenFueTomada, imagenTomada = camera.read()
        if imagenFueTomada:
            _, buffer = cv2.imencode('.jpg', imagenTomada)
            imgBase64 = base64.b64encode(buffer).decode('utf-8')
            _, buffer = cv2.imencode('.jpg', cv2.cvtColor(imagenTomada, cv2.COLOR_BGR2GRAY))
            imgBNBase64 = base64.b64encode(buffer).decode('utf-8')
        # ejemplo de envío de datos al central (ajustá el nombre de evento al tuyo)
        data = {            
                'dosificadorId': dosificador_id,
                'camaras': [
                  {
                    'id': camara_id,
                    'nombre': "Prueba",
                    'imagen_rgb': imgBase64,
                    'imagen_bn': imgBNBase64,
                    'inicio_x': inicio_x,
                    'inicio_y': inicio_y,
                    'fin_x': fin_x,
                    'fin_y': fin_y,
                    'fm_1': fm_1,
                    'fm_2': fm_2,
                    'fm_3': fm_3
                  }]}
        '''
        # Decodificar las imágenes base64 y mostrarlas con OpenCV
        # Imagen RGB
        img_rgb_bytes = base64.b64decode(imgBase64)
        img_rgb_array = np.frombuffer(img_rgb_bytes, dtype=np.uint8)
        img_rgb = cv2.imdecode(img_rgb_array, cv2.IMREAD_COLOR)
        cv2.imshow("Imagen RGB", img_rgb)
        # Imagen BN
        img_bn_bytes = base64.b64decode(imgBNBase64)
        img_bn_array = np.frombuffer(img_bn_bytes, dtype=np.uint8)
        img_bn = cv2.imdecode(img_bn_array, cv2.IMREAD_GRAYSCALE)
        cv2.imshow("Imagen BN", img_bn)
        cv2.waitKey(1)  # Necesario para refrescar la ventana de OpenCV
        '''
        print(f"[{dosificador_id}-{camara_id}] Envio datos")
        sio.emit('eventos.dosificadores.calibracionStatus', data)
        time.sleep(0.1)

if __name__ == "__main__":
    sio.connect(CENTRAL_URL)

    # lanzar hilo para enviar datos cada 2 s
    threading.Thread(target=enviar_datos_periodicos, daemon=True).start()

    # mantener proceso vivo
    sio.wait()
