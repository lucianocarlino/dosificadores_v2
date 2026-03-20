import pymysql
import time
import os
from dotenv import load_dotenv

load_dotenv()


class Configuracion():

    def __init__(self):
        Configuracion._configuraciones = dict()
        Configuracion._ultimoRoundTripBaseDatos = time.time()
        Configuracion._ultimoRoundTripBaseDatosSet = time.time()
        Configuracion.loadConfiguracionFromDatabase(True)
        # logica de obtencion de la base de datos
        print('[Configuracion] >>> [Iniciada Correctamente]')

    @staticmethod
    def loadConfiguracionFromDatabase(ignoreRoundTripTime=False):
        if ignoreRoundTripTime == True or time.time() - Configuracion._ultimoRoundTripBaseDatos > 0.2:
            try:
                cnx = pymysql.connect(
                    user=os.getenv('DB_USER'),
                    password=os.getenv('DB_PASSWORD'),
                    database=os.getenv('DB_DATABASE'),
                    host=os.getenv('DB_HOST')
                )
                print('[Configuracion] >>> [Conectado a la base de datos]')
                cursor = cnx.cursor()
                query = ("SELECT clave,valor FROM configuracion")
                cursor.execute(query)
                for (clave, valor) in cursor:
                    Configuracion._configuraciones[clave] = valor
                cursor.close()
                Configuracion._ultimoRoundTripBaseDatos = time.time()
            except Exception as e:
                print(f'[Configuracion] >>> [Error al conectar a la base de datos: {e}]')
            finally:
                if cnx is not None:
                    cnx.close()

    @staticmethod
    def getValor(clave):
        return Configuracion._configuraciones.get(str(clave).strip())

    @staticmethod
    def setValor(clave, valor):
        cnx = None
        try:
            cnx = pymysql.connect(
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASSWORD'),
                database=os.getenv('DB_DATABASE'),
                host=os.getenv('DB_HOST')
            )
            cursor = cnx.cursor()
            query = "UPDATE configuracion SET " \
                    "valor = %s " \
                    "WHERE clave = %s;"
            values = (valor, clave)
            cursor.execute(query, values)
            cnx.commit()
            cursor.close()
        except Exception as e:
            print(f'[Configuracion] >>> [Error al actualizar configuracion: {e}]')
        finally:
            if cnx is not None:
                cnx.close()
