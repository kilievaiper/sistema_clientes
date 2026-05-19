# =============================================================
# database/connection.py — Capa de acceso a SQLite
# =============================================================
import sqlite3
import os
from config import DB_PATH


def get_connection() -> sqlite3.Connection:
    """
    Devuelve una conexión activa a la base de datos SQLite.
    Crea el archivo y directorio si no existen.
    """
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # filas accesibles por nombre
    conn.execute("PRAGMA foreign_keys = ON") # integridad referencial
    return conn


def inicializar_db():
    """Crea las tablas si no existen (idempotente)."""
    ddl = """
    -- Tabla de clientes (saldo cifrado en BD)
    CREATE TABLE IF NOT EXISTS clientes (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre      TEXT    NOT NULL,
        apellido    TEXT    NOT NULL,
        num_cuenta  TEXT    NOT NULL UNIQUE,
        saldo_enc   TEXT    NOT NULL,          -- saldo cifrado con Fernet
        creado_en   TEXT    DEFAULT (datetime('now'))
    );

    -- Tabla de transacciones
    CREATE TABLE IF NOT EXISTS transacciones (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id  INTEGER NOT NULL,
        tipo        TEXT    NOT NULL CHECK(tipo IN ('deposito','retiro','transferencia')),
        monto_enc   TEXT    NOT NULL,          -- monto cifrado
        descripcion TEXT,
        fecha       TEXT    DEFAULT (datetime('now')),
        FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE CASCADE
    );
    """
    try:
        with get_connection() as conn:
            conn.executescript(ddl)
        print("[DB] Base de datos inicializada correctamente.")
    except sqlite3.Error as e:
        raise RuntimeError(f"Error al inicializar la base de datos: {e}")
