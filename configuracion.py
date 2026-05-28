import os

class Configuracion:
    @staticmethod
    def DIRECTORIO_BASE():
        return  os.path.dirname(os.path.abspath(__file__))
    
    @staticmethod
    def RUTA_BD(directorio):
        return os.path.join(directorio,"base_de_datos.db")

    @staticmethod
    def RUTA_ESQUEMA(directorio):
        return os.path.join(directorio,"esquema.sql")

    @staticmethod
    def ARCHIVOS_CSV(directorio):
        return {
        # ── Nivel 0: entidades raíz (no dependen de nada) ──
        "customers":            os.path.join(directorio, "data", "customers.csv"),
        "products":             os.path.join(directorio, "data", "products.csv"),

        # ── Nivel 1: dependen de customers ──
        "orders":               os.path.join(directorio, "data", "orders.csv"),

        # ── Nivel 2: dependen de orders (y orders depende de customers/products) ──
        "payments":             os.path.join(directorio, "data", "payments.csv"),
        "order_items":          os.path.join(directorio, "data", "order_items.csv"),
        "order_status_history": os.path.join(directorio, "data", "order_status_history.csv"),
        "order_audit":          os.path.join(directorio, "data", "order_audit.csv"),
    }

    @staticmethod
    def PRAGMA_FOREIGN_KEYS():
        return "PRAGMA foreign_keys = ON"

    @staticmethod
    def PRAGMA_WAL_MODE():
        return "PRAGMA journal_mode = WAL;"
    @staticmethod
    def SEPARADOR_MAYOR():
        return "=" * 65

    @staticmethod
    def SEPARADOR_MENOR():
        return "-" * 45