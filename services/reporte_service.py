# =============================================================
# services/reporte_service.py — Estadísticas con Pandas + NumPy
# =============================================================
import numpy as np
import pandas as pd
from typing import Optional
from services.cliente_service import ClienteService


class ReporteService:
    """
    Genera estadísticas y reportes a partir de los datos de clientes.
    Usa NumPy para cálculos vectorizados y Pandas para análisis tabular.
    """

    def __init__(self):
        self._svc = ClienteService()

    def _obtener_dataframe(self) -> pd.DataFrame:
        """Construye un DataFrame con todos los clientes."""
        clientes = self._svc.listar()
        if not clientes:
            return pd.DataFrame(columns=["id", "nombre", "apellido", "num_cuenta", "saldo"])
        datos = [
            {
                "id":         c.id_cliente,
                "nombre":     c.nombre,
                "apellido":   c.apellido,
                "num_cuenta": c.num_cuenta,
                "saldo":      c.saldo,
            }
            for c in clientes
        ]
        return pd.DataFrame(datos)

    # ──────────────────────────────────────────────────────────
    # Estadísticas con NumPy
    # ──────────────────────────────────────────────────────────
    def estadisticas_saldo(self) -> dict:
        """
        Calcula estadísticas descriptivas de los saldos usando NumPy.
        """
        df = self._obtener_dataframe()
        if df.empty:
            return {}

        saldos = np.array(df["saldo"].tolist(), dtype=np.float64)

        return {
            "total_clientes": len(saldos),
            "saldo_total":    round(float(np.sum(saldos)), 2),
            "saldo_promedio": round(float(np.mean(saldos)), 2),
            "saldo_mediana":  round(float(np.median(saldos)), 2),
            "saldo_maximo":   round(float(np.max(saldos)), 2),
            "saldo_minimo":   round(float(np.min(saldos)), 2),
            "desv_estandar":  round(float(np.std(saldos)), 2),
        }

    # ──────────────────────────────────────────────────────────
    # Segmentación con Pandas
    # ──────────────────────────────────────────────────────────
    def segmentar_clientes(self) -> Optional[pd.DataFrame]:
        """
        Clasifica clientes en segmentos según su saldo:
        Bajo (<1000), Medio (1000-10000), Alto (>10000).
        """
        df = self._obtener_dataframe()
        if df.empty:
            return None

        condiciones = [
            df["saldo"] < 1_000,
            (df["saldo"] >= 1_000) & (df["saldo"] <= 10_000),
            df["saldo"] > 10_000,
        ]
        segmentos = ["Bajo", "Medio", "Alto"]
        df["segmento"] = np.select(condiciones, segmentos, default="Indefinido")
        return df[["id", "nombre", "apellido", "saldo", "segmento"]]

    # ──────────────────────────────────────────────────────────
    # Exportar a CSV
    # ──────────────────────────────────────────────────────────
    def exportar_csv(self, ruta: str) -> str:
        """Exporta todos los clientes (sin saldo en texto plano) a CSV."""
        df = self._obtener_dataframe()
        # No exportamos saldo en claro por seguridad; solo metadatos
        df_exportar = df[["id", "nombre", "apellido", "num_cuenta"]]
        df_exportar.to_csv(ruta, index=False, encoding="utf-8")
        return ruta

    # ──────────────────────────────────────────────────────────
    # Cargar desde CSV
    # ──────────────────────────────────────────────────────────
    def cargar_desde_csv(self, ruta: str) -> tuple[int, list[str]]:
        """
        Importa clientes desde un archivo CSV.
        Columnas esperadas: nombre, apellido, num_cuenta, saldo
        Retorna (registros_importados, lista_de_errores).
        """
        from models.cliente import Cliente

        try:
            df = pd.read_csv(ruta, dtype=str).fillna("")
        except Exception as e:
            raise RuntimeError(f"No se pudo leer el CSV: {e}")

        requeridas = {"nombre", "apellido", "num_cuenta", "saldo"}
        if not requeridas.issubset(df.columns):
            raise ValueError(f"El CSV debe contener las columnas: {requeridas}")

        importados = 0
        errores = []
        svc = ClienteService()

        for idx, fila in df.iterrows():
            try:
                cliente = Cliente(
                    nombre=fila["nombre"],
                    apellido=fila["apellido"],
                    num_cuenta=fila["num_cuenta"],
                    saldo=float(fila["saldo"]),
                )
                svc.registrar(cliente)
                importados += 1
            except Exception as e:
                errores.append(f"Fila {idx + 2}: {e}")

        return importados, errores
