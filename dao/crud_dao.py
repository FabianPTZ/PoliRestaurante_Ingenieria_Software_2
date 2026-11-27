from config.conexion import obtener_conexion
from models.entidades import MODULOS


class CrudDAO:

    @staticmethod
    def ejecutar(sql, parametros=(), consulta=False):
        conexion = obtener_conexion()
        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute(sql, parametros)

            if consulta:
                return cursor.fetchall()

            filas = cursor.rowcount
            conexion.commit()
            return filas

        except Exception:
            conexion.rollback()
            raise

        finally:
            if cursor is not None:
                cursor.close()

            conexion.close()

    @classmethod
    def listar(cls, tabla):
        modulo = MODULOS[tabla]
        pk = modulo["pk"]

        columnas = [pk] + [
            campo
            for campo, config in modulo["campos"].items()
            if not config.get("privado")
        ]

        return cls.ejecutar(
            f"SELECT {', '.join(columnas)} "
            f"FROM {tabla} ORDER BY {pk}",
            consulta=True
        )

    @classmethod
    def crear(cls, tabla, datos):
        campos = [
            campo for campo in MODULOS[tabla]["campos"]
            if campo in datos
        ]
        columnas = ", ".join(campos)
        valores = ", ".join(["%s"] * len(campos))

        return cls.ejecutar(
            f"INSERT INTO {tabla} ({columnas}) "
            f"VALUES ({valores})",
            tuple(datos[campo] for campo in campos)
        )

    @classmethod
    def actualizar(cls, tabla, id_registro, datos):
        modulo = MODULOS[tabla]
        pk = modulo["pk"]
        campos = [
            campo for campo in modulo["campos"]
            if campo in datos
        ]

        asignaciones = ", ".join(
            f"{campo} = %s" for campo in campos
        )

        parametros = tuple(
            datos[campo] for campo in campos
        ) + (id_registro,)

        return cls.ejecutar(
            f"UPDATE {tabla} SET {asignaciones} "
            f"WHERE {pk} = %s",
            parametros
        )

    @classmethod
    def eliminar(cls, tabla, id_registro):
        pk = MODULOS[tabla]["pk"]

        return cls.ejecutar(
            f"DELETE FROM {tabla} WHERE {pk} = %s",
            (id_registro,)
        )