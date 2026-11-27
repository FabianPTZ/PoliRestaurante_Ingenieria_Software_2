import os
from threading import Lock
from dotenv import load_dotenv
from mysql.connector import pooling

load_dotenv()


class DatabaseSingleton:

    _instance = None
    _lock = Lock()

    def __new__(cls):

        with cls._lock:

            if cls._instance is None:

                instance = super().__new__(cls)

                instance._pool = pooling.MySQLConnectionPool(
                    pool_name="polirestaurante_pool",
                    pool_size=10,
                    pool_reset_session=True,
                    host=os.getenv("DB_HOST"),
                    port=int(os.getenv("DB_PORT", "3306")),
                    user=os.getenv("DB_USER"),
                    password=os.getenv("DB_PASSWORD"),
                    database=os.getenv("DB_NAME")
                )

                cls._instance = instance

        return cls._instance

    def get_connection(self):
        return self._pool.get_connection()