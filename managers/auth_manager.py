import bcrypt

from dao.usuario_dao import UsuarioDAO


class AuthManager:

    @staticmethod
    def autenticar(rol, usuario_login, contrasena):

        usuario = UsuarioDAO.buscar_usuario(
            rol,
            usuario_login
        )

        if not usuario:
            return None

        if usuario["estado"] != 1:
            return None

        try:
            contrasena_valida = bcrypt.checkpw(
                contrasena.encode("utf-8"),
                usuario["contrasena_hash"].encode("utf-8")
            )

        except (ValueError, TypeError):
            return None

        if not contrasena_valida:
            return None

        return {
            "id_usuario": usuario["id_usuario"],
            "nombre": usuario["nombre"],
            "usuario_login": usuario["usuario_login"],
            "rol": rol
        }