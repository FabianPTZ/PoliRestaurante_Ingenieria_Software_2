from config.conexion import obtener_conexion


class UsuarioDAO:

    ROLES = {
        "administrador": ("administrador", "id_administrador"),
        "mesero": ("mesero", "id_mesero"),
        "cocina": ("cocina", "id_cocina"),
        "cajero": ("cajero", "id_cajero"),
        "domiciliario": ("domiciliario", "id_domiciliario")
    }

    @staticmethod
    def buscar_usuario(rol, usuario_login):

        if rol not in UsuarioDAO.ROLES:
            return None

        tabla, clave = UsuarioDAO.ROLES[rol]

        conexion = obtener_conexion()
        cursor = None

        try:
            cursor = conexion.cursor(dictionary=True)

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

            return cursor.fetchone()

        finally:
            if cursor is not None:
                cursor.close()

            conexion.close()