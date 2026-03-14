import time
import mysql.connector
import time

from dosificador.shared.Configuracion import Configuracion
from dosificador.shared.RaspberryGPIO import RaspberryGPIO
from dosificador.backend.lib.adquisicion.Camara import Camara
from dosificador.backend.lib.adquisicion.SensorValle import SensorValle
from dosificador.backend.lib.actuacion.Estadisticas import Estadisticas
from dosificador.backend.lib.actuacion.Bomba import Bomba
from dosificador.shared.errores.CintaParadaException import CintaParadaException

class Intercomunicador():
  
  def __init__(self):
    self._cnx = mysql.connector.connect(user='root',password="raspberry", database='dosificadordb',buffered=False)
    objIntercomunicacion = self.leerDatosDesdeDB()
    self._kilogramosValleTotal = 0
    self._kilogramosPorHora = 0
    self._tiempoCiclo = 0
    self._mililitrosPorMinuto = 0
    self._tiempoLlenadoDeJeringa = 0 #Jeringa de 60 Mililitros
    self._toneladasAcumuladas = objIntercomunicacion["TONELADAS_ACUMULADAS"]
    self._litrosPorTonelada = 0
    self._toneladasPorHora = 0
    self._litrosAplicados = objIntercomunicacion["LITROS_APLICADOS"]
    self._velocidadVariador = 0 
    
    self._tiempoUltimoInsert = time.time()
    self.ponerEnceroDb() 
    print('[Intercomunicador] >>> [Iniciado Correctamente]')
     
  def setKilogramosValleTotal(self, kvt):
      self._kilogramosValleTotal = kvt
  
  def setkilogramosPorHora(self, kilogramosporhora):
    self._kilogramosPorHora = kilogramosporhora
    
  def settiempoCiclo(self, tiempociclo):
    self._tiempoCiclo = tiempociclo

  def setmililitrosPorMinuto(self, mililitrosporminuto):
    self._mililitrosPorMinuto = mililitrosporminuto
 
  def settiempoLlenadoDeJeringa(self, tiempollenadodejeringa):
    self._tiempoLlenadoDeJeringa = tiempollenadodejeringa

  def setlitrosAplicados(self, litrosaplicados):
    self._litrosAplicados = litrosaplicados

  def setlitrosPorTonelada(self, litrosportonelada):
    self._litrosPorTonelada = litrosportonelada

  def settoneladasPorHora(self, toneladasporhora):
    self._toneladasPorHora = toneladasporhora

  def setvelocidadVariador(self, velocidadvariador):
    self._velocidadVariador = velocidadvariador
  
  def settoneladasAcumuladas(self, toneladasacumuladas):
     self._toneladasAcumuladas = toneladasacumuladas
  
  def setestado(self, estado):
    self._estado=estado

  def guardarDatosEnDB(self):
    if(time.time() - self._tiempoUltimoInsert >20 ):
        print ("---------guardo datos-----")
        cursor = self._cnx.cursor()  
        query = "UPDATE intercomunicador SET "\
                "KILOGRAMOS_VALLE_TOTAL = %s,"\
                "KILOGRAMOS_POR_HORA = %s,"\
                "TIEMPO_CICLO = %s,"\
                "MILILITROS_POR_MINUTO = %s,"\
                "TIEMPO_LLENADO_JERINGA = %s,"\
                "TONELADAS_ACUMULADAS  = %s,"\
                "LITROS_APLICADOS = %s,"\
                "LITROS_POR_TONELADA = %s,"\
                "TONELADAS_POR_HORA = %s,"\
                "VELOCIDAD_VARIADOR  = %s,"\
                "ESTADO = %s"\
                "WHERE id = 4;"    
        values = (self._kilogramosValleTotal,self._kilogramosPorHora,self._tiempoCiclo,self._mililitrosPorMinuto,self._tiempoLlenadoDeJeringa,self._toneladasAcumuladas,self._litrosAplicados,self._litrosPorTonelada,self._toneladasPorHora,self._velocidadVariador,self._estado)   
        try:
          res = cursor.execute(query,values)
          self._cnx.commit ()
          cursor.close()
          self._tiempoUltimoInsert = time.time()
        except Exception as identifier:
          print(identifier)
        

        
  def leerDatosDesdeDB(self):
        self._cnx = mysql.connector.connect(user='root',password="raspberry", database='dosificadordb',buffered=False)
        cursor = self._cnx.cursor(buffered=False,dictionary = True)
        query = ("SELECT * FROM intercomunicador")
        try:
          cursor.execute(query)
          objConfiguracion = cursor.fetchone()
          cursor.close()
          return objConfiguracion
        except Exception as identifier:
          print(identifier)  
 
  def ponerEnceroDb(self):
        cursor = self._cnx.cursor()  
        query = "UPDATE intercomunicador SET "\
                "KILOGRAMOS_VALLE_TOTAL = %s,"\
                "KILOGRAMOS_POR_HORA = %s,"\
                "MILILITROS_POR_MINUTO = %s,"\
                "TIEMPO_LLENADO_JERINGA = %s,"\
                "TONELADAS_POR_HORA = %s,"\
                "VELOCIDAD_VARIADOR  = %s "\
                "WHERE id = 4;"    
        values = (0,0,0,0,0,0)   
        res = cursor.execute(query,values)
        self._cnx.commit ()
        cursor.close()    

  def ponerENceromanualDB(self):
        cursor = self._cnx.cursor()  
        query = "UPDATE intercomunicador SET "\
                "TONELADAS_ACUMULADAS = %s, "\
                "LITROS_APLICADOS = %s "\
                "WHERE id = 4;"    
        values = (0,0)   
        res = cursor.execute(query,values)
        self._cnx.commit ()
        cursor.close()    
