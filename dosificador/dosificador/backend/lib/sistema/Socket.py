import socketio
from dosificador.shared.Configuracion import Configuracion
from dosificador.shared.Intercomunicador import Intercomunicador
import time
from dosificador.backend.lib.actuacion.Estadisticas import Estadisticas

class Socket():
  def __init__(self, objEstadisticas, recargarConfiguracionCamaras):
    Configuracion()
    self._inter=Intercomunicador()
    self._servidorCentral = Configuracion.getValor("servidor_central")
    self._servidorCentralPuerto = Configuracion.getValor("servidor_central_puerto")
    self._connected = False
    self._tiempoReconexion = time.time()
    self._sio = socketio.Client()
    self._estadisticas = objEstadisticas
    @self._sio.event
    def connect():
      self._connected = True
      print('::: Socket Conectado :::')
    @self._sio.event
    def disconnect():
      self._connected = False
      print('::: Socket Desconectado :::')
    @self._sio.on('eventos.dosificadores.changeStatusBroadcast')
    def socketChangeConfig(objConfiguracion):
     self.eventChangeConfig(objConfiguracion)
    @self._sio.on('eventos.dosificadores.requestCalibration')
    def socketRequestCalibration(calibracion):
      print(f'Solicitud de calibracion recibida: {calibracion}')
      Configuracion.setCalibracion(calibracion)

    @self._sio.on('eventos.dosificadores.calibrateWindowBroadcast')
    def socketCalibrateWindowBroadcast(calibrate_data):
      self.calibrateWindowConfig(calibrate_data)
      self._recargarConfiguracionCamaras()


      #   Recibe:
      #   dosificadorId: Mesa 1
      #   camaraId: camara_1
      #   inicio_x: 3
      #   fin_x: 3
      #   inicio_y: 3
      #   fin_y: 3

    @self._sio.on('eventos.dosificadores.calibrateMatrixBroadcast')
    def socketCalibrateMatrixBroadcast(calibrate_data):
      self.calibrateMatrixConfig(calibrate_data)
      self._recargarConfiguracionCamaras()


      #   Recibe:
      # dosificadorId: Mesa 1
      # camaraId: camara_1   
      # fm_1: 3
      # fm_2: 3
      # fm_3: 3

    
    try:
      self._sio.connect('http://'+self._servidorCentral+':'+self._servidorCentralPuerto)
    except Exception as identifier:
      print("===> NO Hay Conexion al Socket <===")
      self._connected = False
    print('[Socket] >>> [Socket Iniciado Correctamente]')

  def reconectarSocket(self):
    if(time.time() - self._tiempoReconexion >40 ):
      self._servidorCentral = Configuracion.getValor("servidor_central")
      self._servidorCentralPuerto = Configuracion.getValor("servidor_central_puerto")
      self._connected = False
      self._sio = socketio.Client()
      @self._sio.event
      def connect():
        self._connected = True
        print('::: Socket Conectado :::')
      @self._sio.event
      def disconnect():
        self._connected = False
        print('::: Socket Desconectado :::')

      @self._sio.on('eventos.dosificadores.changeStatusBroadcast')
      def socketChangeConfig(objConfiguracion):
        self.eventChangeConfig(objConfiguracion)

      @self._sio.on('eventos.dosificadores.requestCalibration')
      def socketRequestCalibration(calibracion):
        print(f'Solicitud de calibracion recibida: {calibracion}')
        Configuracion.setCalibracion(calibracion)

      @self._sio.on('eventos.dosificadores.calibrateWindowBroadcast')
      def socketCalibrateWindowBroadcast(calibrate_data):
        self.calibrateWindowConfig(calibrate_data)
        self._recargarConfiguracionCamaras()


        #   Recibe:
        #   dosificadorId: Mesa 1
        #   camaraId: camara_1
        #   inicio_x: 3
        #   fin_x: 3
        #   inicio_y: 3
        #   fin_y: 3

      @self._sio.on('eventos.dosificadores.calibrateMatrixBroadcast')
      def socketCalibrateMatrixBroadcast(calibrate_data):
        self.calibrateMatrixConfig(calibrate_data)
        self._recargarConfiguracionCamaras()


        #   Recibe:
        # dosificadorId: Mesa 1
        # camaraId: camara_1   
        # fm_1: 3
        # fm_2: 3
        # fm_3: 3

      try:
        self._sio.connect('http://'+self._servidorCentral+':'+self._servidorCentralPuerto)
      except Exception as identifier:
        self._tiempoReconexion = time.time()
        print("===> NO Hay Conneccion al Socket <===")
        self._connected = False
  
  def eventChangeConfig(self,objConfiguracion):
    dosificadores = objConfiguracion["dosificadorId"].split(",")
    for dosificadorId in dosificadores:
        if(dosificadorId == Configuracion.getValor("dosificador_id")):
          if 'litrosAplicados' in objConfiguracion:
            self._inter.ponerENceromanualDB()
            self._estadisticas.ponerValoresEnCero()
           
          if 'litrosPorTonelada' in objConfiguracion:
            Configuracion.setValor("estadistica.litros_por_tonelada",objConfiguracion["litrosPorTonelada"])
          if 'mililitrosPorMinuto' in objConfiguracion:
            Configuracion.setValor("estadisticas.mililitros_por_minuto_manual",objConfiguracion["mililitrosPorMinuto"])
          if 'porcentajeLLenado' in objConfiguracion:
            Configuracion.setValor("porcentaje_llenado",objConfiguracion["porcentajeLLenado"]) 
          if 'dosificadorAlias' in objConfiguracion:
            if 'dosificadorAlias' != None:
              Configuracion.setValor("dosificador_alias",objConfiguracion["dosificadorAlias"]) 
  
  def calibrateWindowConfig(self, calibrate_data):
    if calibrate_data["dosificadorId"] == Configuracion.getValor("dosificador_id"):
      Configuracion.setValor("camara."+calibrate_data["camaraId"]+".punto_uno_x", calibrate_data["inicio_x"])
      Configuracion.setValor("camara."+calibrate_data["camaraId"]+".punto_uno_y", calibrate_data["inicio_y"])
      Configuracion.setValor("camara."+calibrate_data["camaraId"]+".punto_dos_x", calibrate_data["fin_x"])
      Configuracion.setValor("camara."+calibrate_data["camaraId"]+".punto_dos_y", calibrate_data["fin_y"])

  def calibrateMatrixConfig(self, calibrate_data):
    if calibrate_data["dosificadorId"] == Configuracion.getValor("dosificador_id"):
      Configuracion.setValor("camara."+calibrate_data["camaraId"]+".ajuste_uno_funcion_matricial", calibrate_data["fm_1"])
      Configuracion.setValor("camara."+calibrate_data["camaraId"]+".ajuste_dos_funcion_matricial", calibrate_data["fm_2"])
      Configuracion.setValor("camara."+calibrate_data["camaraId"]+".verdes_bajos_color", calibrate_data["fm_3"])

  def isSocketConnected(self):
    return self._connected
  
  def emitReportStatus(self,info):
    self._sio.emit('eventos.dosificadores.reportStatus', info)

  def emitCalibracionStatus(self,info):
    self._sio.emit('eventos.dosificadores.calibracionStatus', info)