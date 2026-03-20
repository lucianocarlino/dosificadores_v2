import platform

# Detectar automáticamente si es una Raspberry Pi
# Método: Verificar si es Linux ARM (armv7l, armv6l o aarch64)
IS_RASPBERRY = platform.system() == 'Linux' and platform.machine() in ['armv7l', 'armv6l', 'aarch64']

if IS_RASPBERRY:
    try:
        import RPi.GPIO as GPIO
    except (ImportError, RuntimeError):
        GPIO = None
else:
    GPIO = None


class RaspberryGPIO():

    def __init__(self):
        if IS_RASPBERRY:
            # obligatorio raspberry pi
            GPIO.setwarnings(False)
            GPIO.setmode(GPIO.BCM)

            # declaracion de entradas
            GPIO.setup(24, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            GPIO.setup(25, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            GPIO.setup(23, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            # GPIO.setup(25, GPIO.IN, pull_up_down=GPIO.PUD_UP)

            # declaracion salidas
            GPIO.setup(18, GPIO.OUT)
            GPIO.setup(26, GPIO.OUT)
            GPIO.setup(6, GPIO.OUT)

            print('[Raspberry GPIO] >>> [Iniciado Correctamente]')
        else:
            print('[Raspberry GPIO] >>> [Modo Desarrollo - GPIO Simulado]')

    @staticmethod
    def parsearBoolean(valor):
        if (valor == 1): return False
        if (valor == 0): return True

    @staticmethod
    def obtenerValorSendorOptico():
        if IS_RASPBERRY:
            return RaspberryGPIO.parsearBoolean(GPIO.input(24))
        return False  # Valor por defecto en desarrollo

    @staticmethod
    def obtenerValorCalibrado():
        if not IS_RASPBERRY:
            return "PAUSADO"  # Valor por defecto en desarrollo
        if (RaspberryGPIO.parsearBoolean(GPIO.input(25))): return "AUTOMATICO"
        if (RaspberryGPIO.parsearBoolean(GPIO.input(23))): return "MANUAL"
        if (not RaspberryGPIO.parsearBoolean(GPIO.input(23)) and not RaspberryGPIO.parsearBoolean(
            GPIO.input(25))): return "PAUSADO"

    @staticmethod
    def checkearLlaveApagado():
        if not IS_RASPBERRY:
            return True  # Valor por defecto en desarrollo
        return RaspberryGPIO.parsearBoolean(GPIO.input(25))

    @staticmethod
    def encenderLedFuncionamiento():
        if IS_RASPBERRY:
            GPIO.output(18, True)
        else:
            print('[Raspberry GPIO] >>> [Encender LED Funcionamiento - Puerto 18]')

    @staticmethod
    def apagarLedFuncionamiento():
        if IS_RASPBERRY:
            GPIO.output(18, False)
        else:
            print('[Raspberry GPIO] >>> [Apagar LED Funcionamiento - Puerto 18]')

    @staticmethod
    def aceleraVariadorMesaInspeccion():
        if IS_RASPBERRY:
            GPIO.output(26, False)
        else:
            print('[Raspberry GPIO] >>> [Acelerar Variador Mesa Inspección - Puerto 26]')

    @staticmethod
    def terminaAcelerarVariadorMesaInspeccion():
        if IS_RASPBERRY:
            GPIO.output(26, True)
        else:
            print('[Raspberry GPIO] >>> [Terminar Acelerar Variador Mesa Inspección - Puerto 26]')

    @staticmethod
    def frenaVariadorMesaInspeccion():
        if IS_RASPBERRY:
            GPIO.output(6, False)
        else:
            print('[Raspberry GPIO] >>> [Frenar Variador Mesa Inspección - Puerto 6]')

    @staticmethod
    def terminaFrenarVariadorMesaInspeccion():
        if IS_RASPBERRY:
            GPIO.output(6, True)
        else:
            print('[Raspberry GPIO] >>> [Terminar Frenar Variador Mesa Inspección - Puerto 6]')
