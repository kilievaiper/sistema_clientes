# =============================================================
# main.py — Punto de entrada del Sistema de Gestión de Clientes
# SENATI — Lenguaje de Programación (Trabajo Final)
# =============================================================
"""
GUÍA DE EJECUCIÓN RÁPIDA
─────────────────────────
1. Crea y activa un entorno virtual:
       python -m venv venv
       venv\\Scripts\\activate        (Windows)
       source venv/bin/activate      (Linux/Mac)

2. Instala las dependencias:
       pip install -r requirements.txt

3. Ejecuta el sistema:
       python main.py

ESTRUCTURA DEL PROYECTO
─────────────────────────
sistema_clientes/
 ├── main.py
 ├── config.py
 ├── requirements.txt
 ├── database/
 │   ├── connection.py    ← SQLite + esquema
 │   └── clientes.db      ← generado automáticamente
 ├── models/
 │   └── cliente.py       ← POO: Persona, Cliente, Transaccion
 ├── services/
 │   ├── crypto_service.py  ← Cifrado Fernet (AES-128)
 │   ├── cliente_service.py ← CRUD con cifrado
 │   └── reporte_service.py ← Pandas + NumPy
 ├── ui/
 │   └── app.py           ← Interfaz Tkinter
 └── data/
     └── clientes_ejemplo.csv
"""

import sys
import traceback
from tkinter import messagebox
import tkinter as tk

# ── Importaciones internas ────────────────────────────────────
try:
    from database.connection import inicializar_db
    from ui.app import App
except ImportError as e:
    # Si falta alguna dependencia, informar al usuario
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror(
        "Dependencia faltante",
        f"Error de importación: {e}\n\n"
        "Ejecuta: pip install -r requirements.txt"
    )
    sys.exit(1)


def main():
    """
    Función principal:
    1. Inicializa la base de datos (crea tablas si no existen)
    2. Lanza la interfaz gráfica
    """
    try:
        # ── Paso 1: Inicializar BD ────────────────────────────
        print("[Main] Inicializando base de datos...")
        inicializar_db()

        # ── Paso 2: Lanzar GUI ────────────────────────────────
        print("[Main] Iniciando interfaz gráfica...")
        app = App()
        app.mainloop()

    except Exception:
        # Captura cualquier error no controlado y lo muestra
        error_msg = traceback.format_exc()
        print(f"[ERROR CRÍTICO]\n{error_msg}")
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "Error crítico",
                f"El sistema encontró un error inesperado:\n\n{error_msg[-400:]}"
            )
        except Exception:
            pass
        sys.exit(1)
    finally:
        print("[Main] Sistema cerrado.")


if __name__ == "__main__":
    main()
