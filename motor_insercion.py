import sqlite3
import csv
import os
from collections import defaultdict
from configuracion import Configuracion

class MotorInsercion:
    def __init__(self,ruta_db,archivos_csv):
        self.ruta_db = ruta_db
        self.archivo_csv = archivos_csv
        self.reporte = {}

    def conectar(self):
        conexion = sqlite3.connect(self.ruta_db)
        conexion.execute(Configuracion.PRAGMA_FOREIGN_KEYS())
        conexion.execute(Configuracion.PRAGMA_WAL_MODE())
        return conexion

    @staticmethod
    def construir_sql_insert(tabla,columnas):
        
        nombres = ",".join(columnas)
        placeholders = ",".join(["?"]*len(columnas))

        return f"INSERT INTO {tabla} ({nombres}) VALUES ({placeholders})"
    
    @staticmethod
    def preparar_fila(fila_csv):
        nueva_fila = []
        for i in fila_csv.values():
            if i == "":
                nueva_fila.append(None)

            else:
                nueva_fila.append(i)
        return tuple(nueva_fila)

    def insertar_tabla(self,conexion: sqlite3.Connection,tabla,ruta_csv):
        if not os.path.exists(ruta_csv):
            print(f" No se encontró el archivo: {ruta_csv}")
            print(f"     Copia data/ desde BaseDeDatos para continuar.")
            return {"insertados": 0, "rechazados": 0, "errores": {}}

        insertados = 0 
        rechazados = 0
        errores = defaultdict(int)

        with open(ruta_csv,"r",encoding="utf-8",newline="") as archivo_csv:
            lector = csv.DictReader(archivo_csv)
            columnas = lector.fieldnames
            sql_insert = self.construir_sql_insert(tabla,columnas)

            for numero_fila, fila_raw in enumerate(lector, start= 2):
                valores = self.preparar_fila(fila_raw)
                try:
                    conexion.execute(sql_insert,valores)
                    insertados += 1

                except sqlite3.IntegrityError as error_integridad:
                    rechazados +=  1
                    errores[str(error_integridad)] += 1
                
                except sqlite3.Error as error_general:
                    rechazados += 1
                    errores[str(error_general)] += 1

        conexion.commit()
        return {"insertados":insertados, "rechazados": rechazados, "errores":dict(errores)}


    def procesar_todo(self):

        print(Configuracion.SEPARADOR_MAYOR())
        print("  MOTOR DE INSERCIÓN MASIVA")
        print(Configuracion.SEPARADOR_MAYOR())

        conexion = self.conectar()

        try:
            for tabla,ruta_csv in self.archivo_csv.items():
                print(f"Nombre de la tabla {tabla}")
                print(f"  Ruta cvs {ruta_csv}")

                resultado = self.insertar_tabla(conexion,tabla,ruta_csv)

                self.reporte[tabla] = resultado

                self._imprimir_resumen_tabla(tabla,resultado)

        except Exception as error:
            conexion.rollback()
        finally:
            conexion.close()

        self._imprimir_reporte_final()


    def _imprimir_resumen_tabla(self, tabla: str, resultado: dict) -> None:

        insertados = resultado["insertados"]
        rechazados = resultado["rechazados"]
        errores = resultado["errores"]

        total = insertados + rechazados
        tasa_exito = (insertados / total * 100) if total > 0 else 0

        print(f"  {'RESULTADO':<15} Insertados: {insertados:>7,} | "
              f"Rechazados: {rechazados:>6,} | "
              f"Tasa éxito: {tasa_exito:.1f}%")

        # Si hubo rechazos, detallar los motivos agrupados.
        # Agrupar evita imprimir el mismo error 5.934 veces.
        if errores:
            print(f"  {'RECHAZOS':<15} Motivos:")
            for motivo, cantidad in sorted(errores.items(), key=lambda x: -x[1]):
                print(f"    -> ({cantidad:>5,}x) {motivo}")

        print(Configuracion.SEPARADOR_MENOR())

    def _imprimir_reporte_final(self) -> None:
        """
        Imprime el reporte consolidado de todas las tablas procesadas.
        """
        print(Configuracion.SEPARADOR_MAYOR())
        print("  REPORTE FINAL DE INSERCIÓN")
        print(Configuracion.SEPARADOR_MAYOR())

        total_insertados = 0
        total_rechazados = 0

        # Imprimir una línea por tabla con totales.
        print(f"  {'TABLA':<30} {'INSERTADOS':>12} {'RECHAZADOS':>12}")
        print(f"  {'-'*30} {'-'*12} {'-'*12}")

        for tabla, resultado in self.reporte.items():
            i = resultado["insertados"]
            r = resultado["rechazados"]
            total_insertados += i
            total_rechazados += r
            print(f"  {tabla:<30} {i:>12,} {r:>12,}")

        print(f"  {'-'*30} {'-'*12} {'-'*12}")
        print(f"  {'TOTAL':<30} {total_insertados:>12,} {total_rechazados:>12,}")

        print(Configuracion.SEPARADOR_MAYOR())

        # Interpretación de los rechazos para que no parezcan errores del sistema.
        if total_rechazados > 0:
            print("  NOTA SOBRE LOS RECHAZOS:")
            print("  Los registros rechazados NO son errores del motor de inserción.")
            print("  Son filas de los CSV que violan constraints definidos en esquema.sql.")
            print("  Ejemplo: order_total = 0 viola CHECK (order_total > 0).")
            print("  El rechazo es el comportamiento CORRECTO — el schema está funcionando.")
            print(Configuracion.SEPARADOR_MAYOR())

if __name__ == "__main__":
    # Crear una instancia del motor con la BD y los archivos CSV configurados.
        motor = MotorInsercion(
        ruta_db=Configuracion.RUTA_BD(Configuracion.DIRECTORIO_BASE()),
        archivos_csv=Configuracion.ARCHIVOS_CSV(Configuracion.DIRECTORIO_BASE()),
    )

    # Ejecutar el proceso completo de inserción.
motor.procesar_todo()
