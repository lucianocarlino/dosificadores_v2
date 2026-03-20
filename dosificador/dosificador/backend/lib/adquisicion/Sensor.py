import RPi.GPIO as GPIO


class Sensor():
    def __init__(self, nombre):
        self._nombre = nombre

        self._GPIO.setwarnings(False)
        self._GPIO.setmode(GPIO.BCM)
        self._sensorOptico = GPIO.setup(24, GPIO.IN, pull_up_down=GPIO.PUD_UP)

        print('[Sensor] >>> [Iniciado Correctamente martin]')
