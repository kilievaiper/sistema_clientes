# =============================================================
# config.py — Configuración global del sistema
# =============================================================
import os

# Ruta base del proyecto
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Base de datos SQLite
DB_PATH = os.path.join(BASE_DIR, "database", "clientes.db")

# Ruta del archivo de clave de cifrado (NO subir a repositorios)
KEY_PATH = os.path.join(BASE_DIR, "database", "secret.key")

# Datos de ejemplo CSV
CSV_PATH = os.path.join(BASE_DIR, "data", "clientes_ejemplo.csv")

# Paleta de colores de la interfaz
COLORS = {
    "primary":    "#1a3a5c",   # Azul oscuro SENATI
    "secondary":  "#2980b9",   # Azul medio
    "accent":     "#27ae60",   # Verde acción
    "danger":     "#c0392b",   # Rojo eliminar
    "bg":         "#f0f4f8",   # Fondo gris claro
    "white":      "#ffffff",
    "text":       "#2c3e50",
    "text_light": "#7f8c8d",
}

FONT_TITLE  = ("Segoe UI", 16, "bold")
FONT_LABEL  = ("Segoe UI", 10)
FONT_BUTTON = ("Segoe UI", 10, "bold")
