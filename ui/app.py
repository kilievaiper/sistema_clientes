# =============================================================
# ui/app.py — Interfaz gráfica principal con Tkinter
# =============================================================
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from config import COLORS, FONT_TITLE, FONT_LABEL, FONT_BUTTON
from models.cliente import Cliente
from services.cliente_service import ClienteService
from services.reporte_service import ReporteService


# ─────────────────────────────────────────────────────────────
# Ventana de formulario (Registrar / Editar)
# ─────────────────────────────────────────────────────────────
class FormularioCliente(tk.Toplevel):
    """Formulario modal para crear o editar un cliente."""

    def __init__(self, parent, cliente: Cliente = None, on_guardar=None):
        super().__init__(parent)
        self.title("Nuevo Cliente" if cliente is None else "Editar Cliente")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.grab_set()               # bloquea ventana principal

        self._cliente_original = cliente
        self._on_guardar = on_guardar
        self._svc = ClienteService()

        self._construir_ui()
        if cliente:
            self._cargar_datos(cliente)

    def _construir_ui(self):
        pad = {"padx": 12, "pady": 6}

        tk.Label(self, text="Registro de Cliente",
                 font=FONT_TITLE, bg=COLORS["bg"],
                 fg=COLORS["primary"]).grid(row=0, column=0, columnspan=2,
                                            pady=(16, 8))

        campos = [("Nombre:", "nombre"), ("Apellido:", "apellido"),
                  ("N° de Cuenta:", "cuenta"), ("Saldo (S/):", "saldo")]
        self._vars = {}

        for i, (label, key) in enumerate(campos, start=1):
            tk.Label(self, text=label, font=FONT_LABEL,
                     bg=COLORS["bg"], fg=COLORS["text"],
                     anchor="e", width=14).grid(row=i, column=0, **pad)
            var = tk.StringVar()
            entry = tk.Entry(self, textvariable=var, font=FONT_LABEL, width=26,
                             relief="solid", bd=1)
            entry.grid(row=i, column=1, **pad)
            self._vars[key] = var

        # Botones
        frame_btns = tk.Frame(self, bg=COLORS["bg"])
        frame_btns.grid(row=len(campos) + 1, column=0, columnspan=2, pady=14)

        tk.Button(frame_btns, text="💾 Guardar", font=FONT_BUTTON,
                  bg=COLORS["accent"], fg="white", relief="flat",
                  padx=16, pady=6,
                  command=self._guardar).pack(side="left", padx=8)

        tk.Button(frame_btns, text="✖ Cancelar", font=FONT_BUTTON,
                  bg=COLORS["danger"], fg="white", relief="flat",
                  padx=16, pady=6,
                  command=self.destroy).pack(side="left", padx=8)

    def _cargar_datos(self, cliente: Cliente):
        self._vars["nombre"].set(cliente.nombre)
        self._vars["apellido"].set(cliente.apellido)
        self._vars["cuenta"].set(cliente.num_cuenta)
        self._vars["saldo"].set(str(cliente.saldo))

    def _guardar(self):
        try:
            cliente = Cliente(
                nombre=self._vars["nombre"].get(),
                apellido=self._vars["apellido"].get(),
                num_cuenta=self._vars["cuenta"].get(),
                saldo=self._vars["saldo"].get(),
            )

            if self._cliente_original:
                cliente.id_cliente = self._cliente_original.id_cliente
                self._svc.actualizar(cliente)
                msg = "Cliente actualizado correctamente."
            else:
                nuevo_id = self._svc.registrar(cliente)
                cliente.id_cliente = nuevo_id
                msg = f"Cliente registrado con ID {nuevo_id}."

            messagebox.showinfo("Éxito", msg, parent=self)
            if self._on_guardar:
                self._on_guardar()
            self.destroy()

        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Error de validación", str(e), parent=self)


# ─────────────────────────────────────────────────────────────
# Ventana de Reportes / Estadísticas
# ─────────────────────────────────────────────────────────────
class VentanaReportes(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Reportes y Estadísticas")
        self.configure(bg=COLORS["bg"])
        self.geometry("540x420")
        self._svc_rep = ReporteService()
        self._construir_ui()

    def _construir_ui(self):
        tk.Label(self, text="📊 Estadísticas de Saldos",
                 font=FONT_TITLE, bg=COLORS["bg"],
                 fg=COLORS["primary"]).pack(pady=(16, 6))

        frame = tk.Frame(self, bg=COLORS["white"], relief="solid", bd=1)
        frame.pack(fill="both", expand=True, padx=20, pady=10)

        try:
            stats = self._svc_rep.estadisticas_saldo()
            if not stats:
                tk.Label(frame, text="No hay clientes registrados.",
                         font=FONT_LABEL, bg=COLORS["white"]).pack(pady=20)
                return

            etiquetas = [
                ("Total de clientes",  stats["total_clientes"]),
                ("Saldo total",        f"S/ {stats['saldo_total']:,.2f}"),
                ("Saldo promedio",     f"S/ {stats['saldo_promedio']:,.2f}"),
                ("Saldo mediana",      f"S/ {stats['saldo_mediana']:,.2f}"),
                ("Saldo máximo",       f"S/ {stats['saldo_maximo']:,.2f}"),
                ("Saldo mínimo",       f"S/ {stats['saldo_minimo']:,.2f}"),
                ("Desviación estándar",f"S/ {stats['desv_estandar']:,.2f}"),
            ]
            for label, valor in etiquetas:
                row = tk.Frame(frame, bg=COLORS["white"])
                row.pack(fill="x", padx=16, pady=3)
                tk.Label(row, text=label + ":", font=FONT_LABEL,
                         bg=COLORS["white"], fg=COLORS["text_light"],
                         width=22, anchor="w").pack(side="left")
                tk.Label(row, text=str(valor), font=(FONT_LABEL[0], 10, "bold"),
                         bg=COLORS["white"], fg=COLORS["primary"]).pack(side="left")

        except Exception as e:
            tk.Label(frame, text=f"Error: {e}",
                     fg=COLORS["danger"], bg=COLORS["white"]).pack(pady=20)

        # Botón exportar CSV
        tk.Button(self, text="⬇ Exportar lista CSV", font=FONT_BUTTON,
                  bg=COLORS["secondary"], fg="white", relief="flat",
                  padx=14, pady=6, command=self._exportar).pack(pady=(0, 14))

    def _exportar(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Guardar reporte"
        )
        if ruta:
            try:
                self._svc_rep.exportar_csv(ruta)
                messagebox.showinfo("Exportado", f"Archivo guardado en:\n{ruta}", parent=self)
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=self)


# ─────────────────────────────────────────────────────────────
# Ventana principal
# ─────────────────────────────────────────────────────────────
class App(tk.Tk):
    """Ventana principal del Sistema de Gestión de Clientes."""

    def __init__(self):
        super().__init__()
        self.title("Sistema de Gestión de Clientes — SENATI")
        self.geometry("900x560")
        self.configure(bg=COLORS["bg"])
        self.resizable(True, True)

        self._svc = ClienteService()
        self._svc_rep = ReporteService()

        self._construir_ui()
        self._cargar_tabla()

    # ──────────────────────────────────────────────────────────
    # Construcción de la interfaz
    # ──────────────────────────────────────────────────────────
    def _construir_ui(self):
        # ── Encabezado ──
        header = tk.Frame(self, bg=COLORS["primary"], height=56)
        header.pack(fill="x")
        tk.Label(header, text="🏦  Sistema de Gestión de Clientes",
                 font=FONT_TITLE, bg=COLORS["primary"],
                 fg=COLORS["white"]).pack(side="left", padx=20, pady=10)

        # ── Barra de herramientas ──
        toolbar = tk.Frame(self, bg=COLORS["secondary"], height=44)
        toolbar.pack(fill="x")

        botones = [
            ("➕ Nuevo",      COLORS["accent"],    self._nuevo_cliente),
            ("✏ Editar",     COLORS["secondary"],  self._editar_cliente),
            ("🗑 Eliminar",  COLORS["danger"],     self._eliminar_cliente),
            ("📊 Reportes",  COLORS["primary"],    self._ver_reportes),
            ("📥 Importar CSV", COLORS["text"],    self._importar_csv),
        ]
        for texto, color, cmd in botones:
            tk.Button(toolbar, text=texto, font=FONT_BUTTON,
                      bg=color, fg="white", relief="flat",
                      padx=12, pady=4, cursor="hand2",
                      command=cmd).pack(side="left", padx=4, pady=6)

        # ── Barra de búsqueda ──
        busqueda_frame = tk.Frame(self, bg=COLORS["bg"])
        busqueda_frame.pack(fill="x", padx=16, pady=(10, 4))

        tk.Label(busqueda_frame, text="🔍 Buscar:", font=FONT_LABEL,
                 bg=COLORS["bg"], fg=COLORS["text"]).pack(side="left")

        self._var_busqueda = tk.StringVar()
        self._var_busqueda.trace_add("write", lambda *_: self._buscar())
        tk.Entry(busqueda_frame, textvariable=self._var_busqueda,
                 font=FONT_LABEL, width=30, relief="solid", bd=1
                 ).pack(side="left", padx=8)

        # ── Tabla (Treeview) ──
        cols = ("ID", "Nombre", "Apellido", "N° Cuenta", "Saldo")
        frame_tabla = tk.Frame(self, bg=COLORS["bg"])
        frame_tabla.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview.Heading",
                         background=COLORS["primary"],
                         foreground="white",
                         font=FONT_BUTTON)
        style.configure("Treeview", rowheight=26, font=FONT_LABEL)
        style.map("Treeview", background=[("selected", COLORS["secondary"])])

        self._tabla = ttk.Treeview(frame_tabla, columns=cols,
                                    show="headings", selectmode="browse")
        anchos = [50, 160, 160, 150, 120]
        for col, ancho in zip(cols, anchos):
            self._tabla.heading(col, text=col)
            self._tabla.column(col, width=ancho, anchor="center")

        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical",
                                   command=self._tabla.yview)
        self._tabla.configure(yscrollcommand=scrollbar.set)

        self._tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # ── Barra de estado ──
        self._var_estado = tk.StringVar(value="Listo")
        tk.Label(self, textvariable=self._var_estado,
                 font=FONT_LABEL, bg=COLORS["primary"],
                 fg=COLORS["white"], anchor="w",
                 padx=10).pack(fill="x", side="bottom")

    # ──────────────────────────────────────────────────────────
    # Carga y refresco de tabla
    # ──────────────────────────────────────────────────────────
    def _cargar_tabla(self, clientes=None):
        """Carga (o recarga) los datos en el Treeview."""
        self._tabla.delete(*self._tabla.get_children())
        try:
            datos = clientes if clientes is not None else self._svc.listar()
            for c in datos:
                self._tabla.insert("", "end", iid=str(c.id_cliente),
                                   values=(c.id_cliente, c.nombre, c.apellido,
                                           c.num_cuenta,
                                           f"S/ {c.saldo:,.2f}"))
            self._var_estado.set(f"Total registros: {len(datos)}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ──────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────
    def _cliente_seleccionado(self) -> "Cliente | None":
        sel = self._tabla.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un cliente de la tabla.")
            return None
        id_sel = int(sel[0])
        return self._svc.buscar_por_id(id_sel)

    def _buscar(self):
        termino = self._var_busqueda.get()
        if termino:
            resultados = self._svc.buscar_por_nombre(termino)
        else:
            resultados = None          # None → cargar todos
        self._cargar_tabla(resultados)

    # ──────────────────────────────────────────────────────────
    # Acciones de los botones
    # ──────────────────────────────────────────────────────────
    def _nuevo_cliente(self):
        FormularioCliente(self, on_guardar=self._cargar_tabla)

    def _editar_cliente(self):
        cliente = self._cliente_seleccionado()
        if cliente:
            FormularioCliente(self, cliente=cliente, on_guardar=self._cargar_tabla)

    def _eliminar_cliente(self):
        cliente = self._cliente_seleccionado()
        if not cliente:
            return
        confirma = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar a {cliente.nombre_completo}?\nEsta acción no se puede deshacer."
        )
        if confirma:
            try:
                self._svc.eliminar(cliente.id_cliente)
                self._cargar_tabla()
                messagebox.showinfo("Eliminado", "Cliente eliminado correctamente.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _ver_reportes(self):
        VentanaReportes(self)

    def _importar_csv(self):
        ruta = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv")],
            title="Seleccionar archivo CSV"
        )
        if not ruta:
            return
        try:
            importados, errores = self._svc_rep.cargar_desde_csv(ruta)
            msg = f"Importados: {importados} clientes."
            if errores:
                msg += f"\n\nErrores ({len(errores)}):\n" + "\n".join(errores[:10])
            messagebox.showinfo("Importación completada", msg)
            self._cargar_tabla()
        except Exception as e:
            messagebox.showerror("Error al importar", str(e))
