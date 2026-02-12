import sqlite3


class ConexionBD:
    """Clase para xestionar a conexión e operacións CRUD na base de datos."""

    def __init__(self, bd_path="bdTendaOrdeadoresBig.db"):
        self.bd_path = bd_path

    def executar_consulta(self, consulta, parametros=()):
        """Executa unha consulta de modificación (INSERT, UPDATE, DELETE)."""
        try:
            with sqlite3.connect(self.bd_path) as conn:
                cursor = conn.cursor()
                cursor.execute(consulta, parametros)
                conn.commit()
                return True
        except sqlite3.Error as e:
            print(f"Erro na base de datos: {e}")
            return False

    def obter_datos(self, consulta, parametros=()):
        """Executa unha consulta de selección e devolve os resultados."""
        try:
            with sqlite3.connect(self.bd_path) as conn:
                cursor = conn.cursor()
                cursor.execute(consulta, parametros)
                return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Erro ao obter datos: {e}")
            return []