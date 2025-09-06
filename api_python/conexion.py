# Puedes guardar este archivo como conectar_db.py

import mysql.connector

def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="control_pacientes"
    )
