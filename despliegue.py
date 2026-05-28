import sqlite3
import os
from configuracion import Configuracion

def verificar_prerequisitos():
    if not os.path.exists(Configuracion.RUTA_ESQUEMA(Configuracion.DIRECTORIO_BASE())):
        print(f"No se encontro esquema.sql en: {Configuracion.RUTA_ESQUEMA}")
        print("  Asegurate de ejecutar este script desde el directorio del proyecto")
        return False
    return True

def desplegar_esquema(conexion: sqlite3.Connection):
    with open(Configuracion.RUTA_ESQUEMA(Configuracion.DIRECTORIO_BASE()),"r",encoding="utf-8") as archivo:
        ddl_completo = archivo.read()
    print(f" Esquema leido: {len(ddl_completo):,} caracteres desde {Configuracion.RUTA_ESQUEMA(Configuracion.DIRECTORIO_BASE())}")

    conexion.executescript(ddl_completo)

    print("Todas las tablas e indices creados correctamente")

def main():

    print(Configuracion.SEPARADOR_MAYOR())
    print("DESPLIEGUE DE BASE DE DATOS")
    print(Configuracion.SEPARADOR_MENOR())

    if not verificar_prerequisitos():
        return
    
    conexion = True

    try:
    
        conexion = sqlite3.connect(Configuracion.RUTA_BD(Configuracion.DIRECTORIO_BASE()))
        print(f"conectado a: {Configuracion.RUTA_BD(Configuracion.DIRECTORIO_BASE())}")

        conexion.execute(Configuracion.PRAGMA_FOREIGN_KEYS())
        print("Foreign Keys activados")

        conexion.execute(Configuracion.PRAGMA_WAL_MODE())
        print("Modo Wal activado para mejor rendimineto desde insercion")

        desplegar_esquema(conexion)
        conexion.commit()

        print(Configuracion.SEPARADOR_MENOR())
       
        print("Base de datos desplegada")
        print()

        print(Configuracion.SEPARADOR_MAYOR())

    except sqlite3.Error as error_sql:
        print(f"Error SQL {error_sql}")
        print("   verifica la sintaxis de esquema.sql")
        if conexion:
            conexion.rollback()
            print("Rollback ejecutado")
    except OSError as error_archivo:
        print(f"error al abrir el archivo {error_archivo}")
    finally:
        if conexion:
            conexion.close()
            print("conexion cerrada")

if __name__ == "__main__":
    main()