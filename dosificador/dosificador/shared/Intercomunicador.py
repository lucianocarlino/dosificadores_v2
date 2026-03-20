import time
import pymysql
import os
from dotenv import load_dotenv

from dosificador.shared.Configuracion import Configuracion
from dosificador.shared.RaspberryGPIO import RaspberryGPIO
from dosificador.backend.lib.adquisicion.Camara import Camara
from dosificador.backend.lib.adquisicion.SensorValle import SensorValle
from dosificador.backend.lib.actuacion.Estadisticas import Estadisticas
from dosificador.backend.lib.actuacion.Bomba import Bomba
from dosificador.shared.errores.CintaParadaException import CintaParadaException

load_dotenv()

class Intercomunicador():

    def __init__(self):
        self._cnx = None
        try:
            self._cnx = pymysql.connect(
                        user=os.getenv('DB_USER'),
                        password=os.getenv('DB_PASSWORD'),
                        database=os.getenv('DB_DATABASE'),
                        host=os.getenv('DB_HOST')
                    )
            objIntercomunicacion = self.leerDatosDesdeDB()
            if objIntercomunicacion is None:
                print('[Intercomunicador] >>> [Error: No se pudieron leer datos iniciales]')
                return
            self._kilogramosValleTotal = 0
            self._kilogramosPorHora = 0
            self._tiempoCiclo = 0
            self._mililitrosPorMinuto = 0
            self._tiempoLlenadoDeJeringa = 0  # Jeringa de 60 Mililitros
            self._toneladasAcumuladas = objIntercomunicacion["TONELADAS_ACUMULADAS"]
            self._litrosPorTonelada = 0
            self._toneladasPorHora = 0
            self._litrosAplicados = objIntercomunicacion["LITROS_APLICADOS"]
            self._velocidadVariador = 0

            self._tiempoUltimoInsert = time.time()
            self.ponerEnceroDb()
            print('[Intercomunicador] >>> [Iniciado Correctamente]')
        except Exception as e:
            print(f'[Intercomunicador] >>> [Error al inicializar: {e}]')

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
        self._estado = estado

    def guardarDatosEnDB(self):
        if (time.time() - self._tiempoUltimoInsert > 20):
            print("---------guardo datos-----")
            cursor = None
            try:
                cursor = self._cnx.cursor()
                query = "UPDATE intercomunicador SET " \
                        "KILOGRAMOS_VALLE_TOTAL = %s," \
                        "KILOGRAMOS_POR_HORA = %s," \
                        "TIEMPO_CICLO = %s," \
                        "MILILITROS_POR_MINUTO = %s," \
                        "TIEMPO_LLENADO_JERINGA = %s," \
                        "TONELADAS_ACUMULADAS = %s," \
                        "LITROS_APLICADOS = %s," \
                        "LITROS_POR_TONELADA = %s," \
                        "TONELADAS_POR_HORA = %s," \
                        "VELOCIDAD_VARIADOR = %s," \
                        "ESTADO = %s " \
                        "WHERE id = 4;"
                values = (self._kilogramosValleTotal, self._kilogramosPorHora, self._tiempoCiclo, self._mililitrosPorMinuto,
                          self._tiempoLlenadoDeJeringa, self._toneladasAcumuladas, self._litrosAplicados,
                          self._litrosPorTonelada, self._toneladasPorHora, self._velocidadVariador, self._estado)
                cursor.execute(query, values)
                self._cnx.commit()
                self._tiempoUltimoInsert = time.time()
            except Exception as e:
                print(f'[Intercomunicador] >>> [Error al guardar datos: {e}]')
            finally:
                if cursor is not None:
                    cursor.close()

    def leerDatosDesdeDB(self):
        cursor = None
        try:
            cursor = self._cnx.cursor(pymysql.cursors.DictCursor)
            query = ("SELECT * FROM intercomunicador")
            cursor.execute(query)
            objConfiguracion = cursor.fetchone()
            return objConfiguracion
        except Exception as e:
            print(f'[Intercomunicador] >>> [Error al leer datos: {e}]')
            return None
        finally:
            if cursor is not None:
                cursor.close()

    def ponerEnceroDb(self):
        cursor = None
        try:
            cursor = self._cnx.cursor()
            query = "UPDATE intercomunicador SET " \
                    "KILOGRAMOS_VALLE_TOTAL = %s," \
                    "KILOGRAMOS_POR_HORA = %s," \
                    "MILILITROS_POR_MINUTO = %s," \
                    "TIEMPO_LLENADO_JERINGA = %s," \
                    "TONELADAS_POR_HORA = %s," \
                    "VELOCIDAD_VARIADOR = %s " \
                    "WHERE id = 4;"
            values = (0, 0, 0, 0, 0, 0)
            cursor.execute(query, values)
            self._cnx.commit()
        except Exception as e:
            print(f'[Intercomunicador] >>> [Error al poner en cero DB: {e}]')
        finally:
            if cursor is not None:
                cursor.close()

    def ponerENceromanualDB(self):
        cursor = None
        try:
            cursor = self._cnx.cursor()
            query = "UPDATE intercomunicador SET " \
                    "TONELADAS_ACUMULADAS = %s, " \
                    "LITROS_APLICADOS = %s " \
                    "WHERE id = 4;"
            values = (0, 0)
            cursor.execute(query, values)
            self._cnx.commit()
        except Exception as e:
            print(f'[Intercomunicador] >>> [Error al poner en cero manual DB: {e}]')
        finally:
            if cursor is not None:
                cursor.close()
