import mysql.connector
import time
class Configuracion():

  def __init__(self):
    Configuracion._configuraciones = dict()
    Configuracion._ultimoRoundTripBaseDatos = time.time()
    Configuracion._ultimoRoundTripBaseDatosSet = time.time()
    Configuracion.loadConfiguracionFromDatabase(True)
    Configuracion._calibracion = False
    # logica de obtencion de la base de datos
    print('[Configuracion] >>> [Iniciada Correctamente]')

  @staticmethod 
  def loadConfiguracionFromDatabase(ignoreRoundTripTime = False):
    if(ignoreRoundTripTime == True or time.time() - Configuracion._ultimoRoundTripBaseDatos > 0.2):
      cnx = mysql.connector.connect(user='root',password="raspberry", database='dosificadordb')
      cursor = cnx.cursor()
      query = ("SELECT clave,valor FROM configuracion")
      cursor.execute(query)
      for (clave, valor) in cursor:
        Configuracion._configuraciones[clave] = valor
      cursor.close()
      Configuracion._ultimoRoundTripBaseDatos = time.time()

  @staticmethod 
  def getValor(clave):
    return Configuracion._configuraciones.get(str(clave).strip())

  @staticmethod
  def setValor(clave,valor):
    
      cnx = mysql.connector.connect(user='root',password="raspberry", database='dosificadordb')
      cursor = cnx.cursor()
      query = "UPDATE configuracion SET "\
              "valor = %s "\
              "WHERE clave = %s;"    
      values = (valor, clave)
      res = cursor.execute(query,values)
      cnx.commit ()
      cursor.close()
      cnx.close()

  @staticmethod
  def getCalibracion():
    return Configuracion._calibracion

  @staticmethod
  def setCalibracion(calibracion):
    Configuracion._calibracion = calibracion