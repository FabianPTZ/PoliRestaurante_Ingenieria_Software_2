
from config.conexion import obtener_conexion


class UsuarioDAO:

    ROLES = {
        "administrador": ("administrador", "id_administrador"),
        "mesero": ("mesero", "id_mesero"),
        "cocina": ("cocina", "id_cocina"),
        "cajero": ("cajero", "id_cajero")
    }

    @staticmethod
    def buscar_usuario_por_login(usuario_login):

        conexion = obtener_conexion()
        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)
            usuarios_encontrados = []

            for rol, (tabla, clave) in UsuarioDAO.ROLES.items():

                consulta = f"""
                    SELECT
                        {clave} AS id_usuario,
                        nombre,
                        usuario_login,
                        contrasena_hash,
                        estado
                    FROM {tabla}
                    WHERE usuario_login = %s
                """

                cursor.execute(consulta, (usuario_login,))
                usuario = cursor.fetchone()

                if usuario:
                    usuario["rol"] = rol
                    usuarios_encontrados.append(usuario)

            # No iniciar sesión si el usuario está duplicado
            if len(usuarios_encontrados) != 1:
                return None

            return usuarios_encontrados[0]

        finally:
            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()
