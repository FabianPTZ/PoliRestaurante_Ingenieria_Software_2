from config.conexion import obtener_conexion
from patterns.singleton import DatabaseSingleton


def probar_conexion():

    conexion = obtener_conexion()
    cursor = None

    try:
        cursor = conexion.cursor()

        cursor.execute("SELECT DATABASE()")
        base_datos = cursor.fetchone()[0]

        cursor.execute("SHOW TABLES")
        tablas = cursor.fetchall()

        print("Conexion exitosa con MySQL")
        print("Base de datos:", base_datos)
        print("Total de tablas:", len(tablas))

        instancia1 = DatabaseSingleton()
        instancia2 = DatabaseSingleton()

        print(
            "Singleton funcionando:",
            instancia1 is instancia2
        )

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


if __name__ == "__main__":
    probar_conexion()