# =============================================================
# models/cliente.py — Clases del dominio (POO)
# Demuestra: encapsulación, herencia y polimorfismo
# =============================================================
from datetime import datetime


# ─────────────────────────────────────────────────────────────
# CLASE BASE — Persona (encapsulación de atributos comunes)
# ─────────────────────────────────────────────────────────────
class Persona:
    """Clase base con datos personales comunes."""

    def __init__(self, nombre: str, apellido: str):
        # Atributos privados → encapsulación
        self.__nombre = self._validar_nombre(nombre)
        self.__apellido = self._validar_nombre(apellido)

    # ── Propiedades (getters / setters con validación) ────────
    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str):
        self.__nombre = self._validar_nombre(valor)

    @property
    def apellido(self) -> str:
        return self.__apellido

    @apellido.setter
    def apellido(self, valor: str):
        self.__apellido = self._validar_nombre(valor)

    @property
    def nombre_completo(self) -> str:
        return f"{self.__nombre} {self.__apellido}"

    # ── Validación privada ────────────────────────────────────
    @staticmethod
    def _validar_nombre(valor: str) -> str:
        """Valida que el nombre no esté vacío y solo contenga letras."""
        if not valor or not valor.strip():
            raise ValueError("El nombre/apellido no puede estar vacío.")
        if not all(c.isalpha() or c.isspace() for c in valor):
            raise ValueError(f"'{valor}' contiene caracteres no permitidos.")
        return valor.strip().title()

    # ── Polimorfismo: cada subclase redefine __str__ ──────────
    def __str__(self) -> str:
        return f"Persona: {self.nombre_completo}"


# ─────────────────────────────────────────────────────────────
# CLASE Cliente — hereda de Persona
# ─────────────────────────────────────────────────────────────
class Cliente(Persona):
    """Representa un cliente del sistema financiero."""

    def __init__(self, nombre: str, apellido: str,
                 num_cuenta: str, saldo: float = 0.0,
                 id_cliente: int = None):
        super().__init__(nombre, apellido)
        self.__num_cuenta = self._validar_cuenta(num_cuenta)
        self.__saldo = self._validar_saldo(saldo)
        self.id_cliente = id_cliente          # asignado por la BD

    # ── Propiedades ───────────────────────────────────────────
    @property
    def num_cuenta(self) -> str:
        return self.__num_cuenta

    @property
    def saldo(self) -> float:
        return self.__saldo

    @saldo.setter
    def saldo(self, valor: float):
        self.__saldo = self._validar_saldo(valor)

    # ── Validaciones ──────────────────────────────────────────
    @staticmethod
    def _validar_cuenta(valor: str) -> str:
        valor = valor.strip()
        if len(valor) < 8 or not valor.isdigit():
            raise ValueError("El número de cuenta debe tener mínimo 8 dígitos numéricos.")
        return valor

    @staticmethod
    def _validar_saldo(valor) -> float:
        try:
            saldo = float(valor)
        except (TypeError, ValueError):
            raise ValueError("El saldo debe ser un número.")
        if saldo < 0:
            raise ValueError("El saldo no puede ser negativo.")
        return round(saldo, 2)

    def __str__(self) -> str:
        return (f"Cliente [{self.id_cliente}]: {self.nombre_completo} | "
                f"Cuenta: {self.num_cuenta} | Saldo: S/ {self.saldo:,.2f}")

    def to_dict(self) -> dict:
        """Serializa el objeto para inserción en BD."""
        return {
            "nombre":     self.nombre,
            "apellido":   self.apellido,
            "num_cuenta": self.num_cuenta,
            "saldo":      self.saldo,
        }


# ─────────────────────────────────────────────────────────────
# CLASE Transaccion — hereda de Cliente (relación de composición)
# ─────────────────────────────────────────────────────────────
class Transaccion:
    """
    Registra movimientos financieros asociados a un cliente.
    Polimorfismo: deposito() y retiro() modifican el saldo de forma distinta.
    """
    TIPOS_VALIDOS = ("deposito", "retiro", "transferencia")

    def __init__(self, cliente: Cliente, tipo: str,
                 monto: float, descripcion: str = ""):
        if tipo not in self.TIPOS_VALIDOS:
            raise ValueError(f"Tipo inválido. Use: {self.TIPOS_VALIDOS}")
        if monto <= 0:
            raise ValueError("El monto debe ser mayor a cero.")

        self.cliente = cliente
        self.tipo = tipo
        self.monto = round(float(monto), 2)
        self.descripcion = descripcion
        self.fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def aplicar(self):
        """Aplica la transacción al saldo del cliente (polimorfismo por tipo)."""
        match self.tipo:
            case "deposito":
                self.cliente.saldo = self.cliente.saldo + self.monto
            case "retiro":
                if self.monto > self.cliente.saldo:
                    raise ValueError("Saldo insuficiente para el retiro.")
                self.cliente.saldo = self.cliente.saldo - self.monto
            case "transferencia":
                if self.monto > self.cliente.saldo:
                    raise ValueError("Saldo insuficiente para la transferencia.")
                self.cliente.saldo = self.cliente.saldo - self.monto

    def __str__(self) -> str:
        return (f"[{self.fecha}] {self.tipo.upper()} — "
                f"S/ {self.monto:,.2f} | {self.cliente.nombre_completo}")
