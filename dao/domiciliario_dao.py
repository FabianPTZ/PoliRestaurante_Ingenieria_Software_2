
from config.conexion import obtener_conexion


class DomiciliarioDAO:

    @staticmethod
    def crear(datos):

        conexion = obtener_conexion()

        if conexion is None:
            raise Exception("No se pudo conectar con la base de datos.")

        cursor = None

        try:
            cursor = conexion.cursor()

            # Registrar los datos personales
            consulta_usuario = """
                INSERT INTO usuario (
                    tipo_documento,
                    num_documento,
                    nombres,
                    apellidos,
                    telefono,
                    correo,
                    `contraseña`,
                    estado
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """

            cursor.execute(
                consulta_usuario,
                (
                    datos["tipo_documento"],
                    datos["num_documento"],
                    datos["nombres"],
                    datos["apellidos"],
                    datos["telefono"],
                    datos["correo"],
                    datos["contrasena_hash"],
                    "Activo"
                )
            )

            id_usuario = cursor.lastrowid

            # Registrar los datos del domiciliario
            consulta_domiciliario = """
                INSERT INTO domiciliario (
                    id_usuario,
                    estado,
                    tipo_vehiculo,
                    placa_vehiculo
                )
                VALUES (%s, %s, %s, %s)
            """

            cursor.execute(
                consulta_domiciliario,
                (
                    id_usuario,
                    "Activo",
                    datos["tipo_vehiculo"],
                    datos["placa_vehiculo"]
                )
            )

            conexion.commit()

            return id_usuario

        except Exception:
            conexion.rollback()
            raise

        finally:
            if cursor is not None:
                cursor.close()

            conexion.close()
    @staticmethod
    def listar():

        conexion = obtener_conexion()

        if conexion is None:
            raise Exception("No se pudo conectar con la base de datos.")

        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

            consulta = """
                SELECT
                    d.id_domiciliario,
                    u.tipo_documento,
                    u.num_documento,
                    u.nombres,
                    u.apellidos,
                    u.telefono,
                    u.correo,
                    d.estado,
                    d.tipo_vehiculo,
                    d.placa_vehiculo
                FROM domiciliario d
                INNER JOIN usuario u
                    ON d.id_usuario = u.id_Usuario
                ORDER BY d.id_domiciliario DESC
            """

            cursor.execute(consulta)

            return cursor.fetchall()

        finally:
            if cursor is not None:
                cursor.close()

            conexion.close()