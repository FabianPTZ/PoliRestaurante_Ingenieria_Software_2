
import bcrypt

from dao.domiciliario_dao import DomiciliarioDAO


class DomiciliarioManager:

    @staticmethod
    def crear(datos):

        campos = [
            "tipo_documento",
            "num_documento",
            "nombres",
            "apellidos",
            "telefono",
            "correo",
            "contrasena",
            "tipo_vehiculo",
            "placa_vehiculo"
        ]

        for campo in campos:
            if not datos.get(campo, "").strip():
                raise ValueError(
                    f"El campo {campo} es obligatorio."
                )

        correo = datos["correo"].strip().lower()

        if "@" not in correo or "." not in correo:
            raise ValueError("El correo electrónico no es válido.")

        contrasena = datos["contrasena"]

        if len(contrasena) < 8:
            raise ValueError(
                "La contraseña debe tener al menos 8 caracteres."
            )

        contrasena_hash = bcrypt.hashpw(
            contrasena.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        datos_registro = {
            "tipo_documento": datos["tipo_documento"].strip(),
            "num_documento": datos["num_documento"].strip(),
            "nombres": datos["nombres"].strip(),
            "apellidos": datos["apellidos"].strip(),
            "telefono": datos["telefono"].strip(),
            "correo": correo,
            "contrasena_hash": contrasena_hash,
            "tipo_vehiculo": datos["tipo_vehiculo"].strip(),
            "placa_vehiculo": datos["placa_vehiculo"].strip()
        }

        return DomiciliarioDAO.crear(datos_registro)
    @staticmethod
    def listar():
        return DomiciliarioDAO.listar()