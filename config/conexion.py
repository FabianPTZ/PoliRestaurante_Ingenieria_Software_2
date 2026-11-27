from patterns.singleton import DatabaseSingleton


def obtener_conexion():
    return DatabaseSingleton().get_connection()