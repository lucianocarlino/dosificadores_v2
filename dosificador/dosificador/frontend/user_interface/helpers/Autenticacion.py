import mysql.connector
import time


class Autenticacion():

    def __init__(self):
        Autenticacion._usuarioLogueado = False

    @staticmethod
    def usuarioLogueado():
        return Autenticacion._usuarioLogueado

    @staticmethod
    def login(password):
        if password == "martin":
            Autenticacion._usuarioLogueado = True
            return True
        else:
            return False
