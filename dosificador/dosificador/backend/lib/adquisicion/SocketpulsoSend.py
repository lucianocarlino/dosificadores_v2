import socket
import pickle
import time


class SocketpulsoSend():
    def __init__(self):
        try:
            self._HOST = "192.168.10.13"  # IP ESCLAVO
            self._PORT = 9005
            self._s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._s.connect((self._HOST, self._PORT))
            if (self._s.connect):
                print('socket conectado')
        except:
            print('socket rechazado desde esclavo')

    def enviarDatos(self, pulso):
        self._variable = pulso
        self._data_string = pickle.dumps(self._variable)
        self._s.send(self._data_string)
        # self._s.close()
        print('enviando datos al maestro')

    def conectarSocket(self):
        try:
            self._HOST = "192.168.10.13"  # IP ESCLAVO
            self._PORT = 9005
            self._s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._s.connect((self._HOST, self._PORT))
            if (self._s.connect):
                print('socket conectado')
                return True
        except:
            print('socket rechazado desde esclavo')
            return False
