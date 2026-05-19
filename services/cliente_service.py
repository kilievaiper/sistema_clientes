# =============================================================
# services/cliente_service.py — Lógica CRUD con cifrado
# =============================================================
import sqlite3
from typing import Optional
from models.cliente import Cliente
from database.connection import get_connection
from services.crypto_service import crypto


class ClienteService:
    """
    Capa de servicio que gestiona las operaciones CRUD sobre
    la tabla 'clientes', cifrando el saldo antes de persistirlo.
    """

    # ──────────────────────────────────────────────────────────
    # CREATE
    # ──────────────────────────────────────────────────────────
    def registrar(self, cliente: Cliente) -> int:
        """
        Inserta un nuevo cliente en la BD.
        El saldo se cifra antes de guardarse.
        Retorna el ID generado.
        """
        saldo_enc = crypto.cifrar(str(cliente.saldo))
        sql = """
            INSERT INTO clientes (nombre, apellido, num_cuenta, saldo_enc)
            VALUES (?, ?, ?, ?)
        """
        try:
            with get_connection() as conn:
                cursor = conn.execute(
                    sql,
                    (cliente.nombre, cliente.apellido,
                     cliente.num_cuenta, saldo_enc)
                )
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            raise ValueError(f"El número de cuenta '{cliente.num_cuenta}' ya existe.")
        except sqlite3.Error as e:
            raise RuntimeError(f"Error al registrar cliente: {e}")

    # ──────────────────────────────────────────────────────────
    # READ — todos
    # ──────────────────────────────────────────────────────────
    def listar(self) -> list[Cliente]:
        """Devuelve todos los clientes con saldo descifrado."""
        sql = "SELECT id, nombre, apellido, num_cuenta, saldo_enc FROM clientes ORDER BY apellido"
        try:
            with get_connection() as conn:
                filas = conn.execute(sql).fetchall()
            return [self._fila_a_cliente(f) for f in filas]
        except sqlite3.Error as e:
            raise RuntimeError(f"Error al listar clientes: {e}")

    # ──────────────────────────────────────────────────────────
    # READ — por ID o cuenta
    # ──────────────────────────────────────────────────────────
    def buscar_por_id(self, id_cliente: int) -> Optional[Cliente]:
        sql = "SELECT id, nombre, apellido, num_cuenta, saldo_enc FROM clientes WHERE id = ?"
        try:
            with get_connection() as conn:
                fila = conn.execute(sql, (id_cliente,)).fetchone()
            return self._fila_a_cliente(fila) if fila else None
        except sqlite3.Error as e:
            raise RuntimeError(f"Error al buscar cliente: {e}")

    def buscar_por_nombre(self, termino: str) -> list[Cliente]:
        """Búsqueda parcial por nombre o apellido (case-insensitive)."""
        sql = """
            SELECT id, nombre, apellido, num_cuenta, saldo_enc
            FROM clientes
            WHERE nombre LIKE ? OR apellido LIKE ?
            ORDER BY apellido
        """
        patron = f"%{termino.strip()}%"
        try:
            with get_connection() as conn:
                filas = conn.execute(sql, (patron, patron)).fetchall()
            return [self._fila_a_cliente(f) for f in filas]
        except sqlite3.Error as e:
            raise RuntimeError(f"Error en búsqueda: {e}")

    # ──────────────────────────────────────────────────────────
    # UPDATE
    # ──────────────────────────────────────────────────────────
    def actualizar(self, cliente: Cliente) -> bool:
        """Actualiza los datos de un cliente existente."""
        if cliente.id_cliente is None:
            raise ValueError("El cliente no tiene ID asignado.")
        saldo_enc = crypto.cifrar(str(cliente.saldo))
        sql = """
            UPDATE clientes
            SET nombre = ?, apellido = ?, num_cuenta = ?, saldo_enc = ?
            WHERE id = ?
        """
        try:
            with get_connection() as conn:
                cursor = conn.execute(
                    sql,
                    (cliente.nombre, cliente.apellido,
                     cliente.num_cuenta, saldo_enc, cliente.id_cliente)
                )
            return cursor.rowcount > 0
        except sqlite3.IntegrityError:
            raise ValueError("El número de cuenta ya pertenece a otro cliente.")
        except sqlite3.Error as e:
            raise RuntimeError(f"Error al actualizar cliente: {e}")

    # ──────────────────────────────────────────────────────────
    # DELETE
    # ──────────────────────────────────────────────────────────
    def eliminar(self, id_cliente: int) -> bool:
        """Elimina un cliente y sus transacciones (CASCADE)."""
        sql = "DELETE FROM clientes WHERE id = ?"
        try:
            with get_connection() as conn:
                cursor = conn.execute(sql, (id_cliente,))
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            raise RuntimeError(f"Error al eliminar cliente: {e}")

    # ──────────────────────────────────────────────────────────
    # Helper privado
    # ──────────────────────────────────────────────────────────
    @staticmethod
    def _fila_a_cliente(fila) -> Cliente:
        """Convierte una fila SQLite en un objeto Cliente (descifra saldo)."""
        try:
            saldo = float(crypto.descifrar(fila["saldo_enc"]))
        except Exception:
            saldo = 0.0   # fallback seguro si hay corrupción
        return Cliente(
            nombre=fila["nombre"],
            apellido=fila["apellido"],
            num_cuenta=fila["num_cuenta"],
            saldo=saldo,
            id_cliente=fila["id"],
        )
