from config.conexion import obtener_conexion
from models.producto import Producto


class ProductoDAO:

    @staticmethod
    def listar():
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        try:
            cursor.execute("""
                SELECT
                    p.id_producto,
                    p.nombre,
                    p.descripcion,
                    p.precio,
                    p.disponibilidad,
                    p.id_categoria,
                    c.nombre AS categoria
                FROM producto p
                INNER JOIN categoria c
                    ON p.id_categoria = c.id_categoria
                ORDER BY p.id_producto
            """)

            return [
                Producto(**fila)
                for fila in cursor.fetchall()
            ]

        finally:
            cursor.close()
            conexion.close()

    @staticmethod
    def crear(producto):
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        try:
            cursor.execute("""
                INSERT INTO producto (
                    nombre,
                    descripcion,
                    precio,
                    disponibilidad,
                    id_categoria
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                producto.nombre,
                producto.descripcion,
                producto.precio,
                producto.disponibilidad,
                producto.id_categoria
            ))

            conexion.commit()

        except Exception:
            conexion.rollback()
            raise

        finally:
            cursor.close()
            conexion.close()

    @staticmethod
    def actualizar(producto):
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        try:
            cursor.execute("""
                UPDATE producto
                SET nombre = %s,
                    descripcion = %s,
                    precio = %s,
                    disponibilidad = %s,
                    id_categoria = %s
                WHERE id_producto = %s
            """, (
                producto.nombre,
                producto.descripcion,
                producto.precio,
                producto.disponibilidad,
                producto.id_categoria,
                producto.id_producto
            ))

            conexion.commit()

        except Exception:
            conexion.rollback()
            raise

        finally:
            cursor.close()
            conexion.close()

    @staticmethod
    def eliminar(id_producto):
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        try:
            cursor.execute("""
                DELETE FROM producto
                WHERE id_producto = %s
            """, (id_producto,))

            if cursor.rowcount == 0:
                raise ValueError("El producto no existe.")

            conexion.commit()

        except Exception:
            conexion.rollback()
            raise

        finally:
            cursor.close()
            conexion.close()