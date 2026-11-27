from config.conexion import obtener_conexion
from models.categoria import Categoria


class CategoriaDAO:

    @staticmethod
    def listar():
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        try:
            cursor.execute("""
                SELECT id_categoria, nombre
                FROM categoria
                ORDER BY id_categoria
            """)

            return [
                Categoria(**fila)
                for fila in cursor.fetchall()
            ]

        finally:
            cursor.close()
            conexion.close()

    @staticmethod
    def crear(categoria):
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        try:
            cursor.execute("""
                INSERT INTO categoria (nombre)
                VALUES (%s)
            """, (categoria.nombre,))

            conexion.commit()

        except Exception:
            conexion.rollback()
            raise

        finally:
            cursor.close()
            conexion.close()

    @staticmethod
    def actualizar(categoria):
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        try:
            cursor.execute("""
                UPDATE categoria
                SET nombre = %s
                WHERE id_categoria = %s
            """, (
                categoria.nombre,
                categoria.id_categoria
            ))

            conexion.commit()

        except Exception:
            conexion.rollback()
            raise

        finally:
            cursor.close()
            conexion.close()

    @staticmethod
    def eliminar(id_categoria):
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        try:
            cursor.execute("""
                DELETE FROM categoria
                WHERE id_categoria = %s
            """, (id_categoria,))

            conexion.commit()

        except Exception:
            conexion.rollback()
            raise

        finally:
            cursor.close()
            conexion.close()