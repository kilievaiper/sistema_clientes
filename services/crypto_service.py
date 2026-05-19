# =============================================================
# services/crypto_service.py — Cifrado simétrico con Fernet
# Equivalente moderno y seguro a PyCrypto (AES-128 en CBC+HMAC)
# =============================================================
import os
from cryptography.fernet import Fernet
from config import KEY_PATH


class CryptoService:
    """
    Servicio de cifrado/descifrado usando Fernet (AES-128 + HMAC-SHA256).
    La clave se genera una sola vez y se persiste en disco.
    """

    def __init__(self):
        self._cipher = Fernet(self._cargar_o_generar_clave())

    # ----------------------------------------------------------
    # Gestión de clave
    # ----------------------------------------------------------
    @staticmethod
    def _cargar_o_generar_clave() -> bytes:
        """Carga la clave existente o genera una nueva."""
        os.makedirs(os.path.dirname(KEY_PATH), exist_ok=True)

        if os.path.exists(KEY_PATH):
            with open(KEY_PATH, "rb") as f:
                return f.read()

        # Primera ejecución: genera y guarda la clave
        clave = Fernet.generate_key()
        with open(KEY_PATH, "wb") as f:
            f.write(clave)
        print("[CryptoService] Nueva clave generada y guardada.")
        return clave

    # ----------------------------------------------------------
    # API pública
    # ----------------------------------------------------------
    def cifrar(self, texto: str) -> str:
        """Cifra un string y devuelve el token cifrado como string."""
        try:
            return self._cipher.encrypt(texto.encode()).decode()
        except Exception as e:
            raise RuntimeError(f"Error al cifrar: {e}")

    def descifrar(self, token: str) -> str:
        """Descifra un token y devuelve el texto original."""
        try:
            return self._cipher.decrypt(token.encode()).decode()
        except Exception as e:
            raise RuntimeError(f"Error al descifrar (token inválido): {e}")


# Instancia global (singleton) para reutilizar en todo el proyecto
crypto = CryptoService()
