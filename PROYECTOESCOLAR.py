import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from datetime import datetime

DB_NAME = "planetPET"
META_BOTELLAS = 120


class PlanetPETApp:
    def __init__(self, root):
        self.root = root
        self.root.title("planetPET - Sistema de Recolección de Botellas PET")
        self.root.geometry("1240x760")
        self.root.minsize(1000, 650)
        self.root.configure(bg="#EAF4FF")

        self.crear_bd()
        self.crear_interfaz()
        self.cargar_grupos_combobox()
        self.cargar_tabla_entregas()
        self.cargar_tabla_reporte()
        self.actualizar_resumen_global()

    def conectar(self):
        return sqlite3.connect(DB_NAME)

    def crear_bd(self):
        conn = self.conectar()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alumnos (
                matricula TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                grupo TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entregas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                matricula TEXT NOT NULL,
                botellas INTEGER NOT NULL,
                fecha TEXT NOT NULL,
                FOREIGN KEY (matricula) REFERENCES alumnos(matricula)
            )
        """)

        conn.commit()
        conn.close()

    def crear_interfaz(self):
        cabecera = tk.Frame(self.root, bg="#174EA6")
        cabecera.pack(fill="x", padx=10, pady=(8, 0))

        logo = tk.Canvas(
            cabecera,
            width=76,
            height=76,
            bg="#174EA6",
            highlightthickness=0
        )
        logo.pack(side="left", padx=12, pady=6)

        logo.create_oval(
            5, 5, 71, 71,
            fill="#DCEBFF",
            outline="#AFCBFF",
            width=2
        )

        logo.create_oval(
            11, 26, 65, 53,
            outline="#67B7FF",
            width=4
        )

        logo.create_oval(
            22, 17, 57, 56,
            fill="#2F80ED",
            outline="#1D5FBF",
            width=2
        )

        logo.create_oval(
            29, 25, 42, 32,
            fill="#AFCBFF",
            outline=""
        )

        logo.create_oval(
            40, 38, 51, 46,
            fill="#AFCBFF",
            outline=""
        )

        logo.create_oval(
            45, 12, 59, 23,
            fill="#EAF4FF",
            outline="#174EA6",
            width=1
        )

        logo.create_line(
            48, 21, 56, 14,
            fill="#174EA6",
            width=2
        )

        titulo = tk.Label(
            cabecera,
            text="PlanetPET",
            font=("Segoe UI", 20, "bold"),
            bg="#174EA6",
            fg="white"
        )
        titulo.pack(side="left", pady=10)

        subtitulo = tk.Label(
            self.root,
            text=f"Meta individual: {META_BOTELLAS} botellas PET",
            font=("Segoe UI", 11, "bold"),
            bg="#EAF4FF",
            fg="#174EA6"
        )
        subtitulo.pack()

        self.seccion_resumen_global()

        contenedor = tk.Frame(self.root, bg="#EAF4FF")
        contenedor.pack(fill="both", expand=True, padx=10, pady=10)

        self.panel_izq = tk.Frame(
            contenedor,
            bg="#FFFFFF",
            bd=2,
            relief="groove"
        )
        self.panel_izq.pack(side="left", fill="y", padx=(0, 8))

        self.panel_der = tk.Frame(
            contenedor,
            bg="#FFFFFF",
            bd=2,
            relief="groove"
        )
        self.panel_der.pack(side="right", fill="both", expand=True)

        self.seccion_alumnos()
        self.seccion_busqueda()
        self.seccion_reporte()
        self.seccion_tabla_entregas()

    def seccion_resumen_global(self):
        resumen = tk.Frame(
            self.root,
            bg="#FFFFFF",
            bd=2,
            relief="groove"
        )
        resumen.pack(fill="x", padx=10, pady=10)

        tk.Label(
            resumen,
            text="Resumen global de recolección",
            font=("Segoe UI", 14, "bold"),
            bg="#FFFFFF",
            fg="#1D5FBF"
        ).pack(pady=(8, 5))

        columnas = (
            "Alumnos registrados",
            "Botellas recolectadas",
            "Meta cumplida",
            "Avance global"
        )

        self.tree_resumen = ttk.Treeview(
            resumen,
            columns=columnas,
            show="headings",
            height=1
        )

        for columna in columnas:
            self.tree_resumen.heading(
                columna,
                text=columna
            )
            self.tree_resumen.column(
                columna,
                anchor="center",
                width=250
            )

        self.tree_resumen.pack(
            fill="x",
            padx=10,
            pady=8
        )

    def actualizar_resumen_global(self):
        conn = self.conectar()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM alumnos")
        alumnos = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(SUM(botellas), 0)
            FROM entregas
        """)
        botellas = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM (
                SELECT a.matricula
                FROM alumnos a
                LEFT JOIN entregas e
                ON a.matricula = e.matricula
                GROUP BY a.matricula
                HAVING COALESCE(SUM(e.botellas), 0) >= ?
            )
        """, (META_BOTELLAS,))

        cumplidos = cursor.fetchone()[0]

        conn.close()

        if alumnos > 0:
            avance = (cumplidos / alumnos) * 100
        else:
            avance = 0

        for item in self.tree_resumen.get_children():
            self.tree_resumen.delete(item)

        self.tree_resumen.insert(
            "",
            tk.END,
            values=(
                alumnos,
                botellas,
                cumplidos,
                f"{avance:.1f}%"
            )
        )

    def seccion_alumnos(self):
        lbl = tk.Label(
            self.panel_izq,
            text="Registro de alumno",
            font=("Segoe UI", 14, "bold"),
            bg="#FFFFFF",
            fg="#1D5FBF"
        )
        lbl.pack(pady=(15, 10))

        frm = tk.Frame(self.panel_izq, bg="#FFFFFF")
        frm.pack(padx=15, pady=5, fill="x")

        tk.Label(
            frm,
            text="Matrícula:",
            bg="#FFFFFF",
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w", pady=5)

        self.entry_matricula = tk.Entry(frm, width=30)
        self.entry_matricula.grid(row=0, column=1, pady=5)

        tk.Label(
            frm,
            text="Nombre:",
            bg="#FFFFFF",
            font=("Segoe UI", 10, "bold")
        ).grid(row=1, column=0, sticky="w", pady=5)

        self.entry_nombre = tk.Entry(frm, width=30)
        self.entry_nombre.grid(row=1, column=1, pady=5)

        tk.Label(
            frm,
            text="Grupo:",
            bg="#FFFFFF",
            font=("Segoe UI", 10, "bold")
        ).grid(row=2, column=0, sticky="w", pady=5)

        self.entry_grupo = tk.Entry(frm, width=30)
        self.entry_grupo.grid(row=2, column=1, pady=5)

        tk.Button(
            frm,
            text="Registrar alumno",
            width=20,
            bg="#174EA6",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            command=self.registrar_alumno
        ).grid(row=3, column=0, columnspan=2, pady=10)

        tk.Button(
            frm,
            text="Limpiar campos",
            width=20,
            bg="#54708F",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            command=self.limpiar_formulario_alumno
        ).grid(row=4, column=0, columnspan=2, pady=(0, 8))

        ttk.Separator(
            self.panel_izq,
            orient="horizontal"
        ).pack(fill="x", padx=10, pady=10)

    def seccion_busqueda(self):
        lbl = tk.Label(
            self.panel_izq,
            text="Registro de entrega",
            font=("Segoe UI", 14, "bold"),
            bg="#FFFFFF",
            fg="#1D5FBF"
        )
        lbl.pack(pady=(5, 10))

        frm = tk.Frame(self.panel_izq, bg="#FFFFFF")
        frm.pack(padx=15, pady=5, fill="x")

        tk.Label(
            frm,
            text="Buscar matrícula:",
            bg="#FFFFFF",
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w", pady=5)

        self.entry_buscar = tk.Entry(frm, width=20)
        self.entry_buscar.grid(row=0, column=1, pady=5)

        tk.Button(
            frm,
            text="Buscar",
            width=12,
            bg="#1D5FBF",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            command=self.buscar_alumno
        ).grid(row=0, column=2, padx=5)

        self.lbl_info_alumno = tk.Label(
            frm,
            text="Alumno: ---",
            bg="#FFFFFF",
            font=("Segoe UI", 10),
            fg="#263B5E",
            justify="left"
        )
        self.lbl_info_alumno.grid(
            row=1,
            column=0,
            columnspan=3,
            sticky="w",
            pady=8
        )

        self.lbl_avance = tk.Label(
            frm,
            text="Entregadas: 0 | Pendientes: 120 | Avance: 0%",
            bg="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            fg="#174EA6",
            justify="left"
        )
        self.lbl_avance.grid(
            row=2,
            column=0,
            columnspan=3,
            sticky="w",
            pady=5
        )

        tk.Label(
            frm,
            text="Botellas entregadas:",
            bg="#FFFFFF",
            font=("Segoe UI", 10, "bold")
        ).grid(row=3, column=0, sticky="w", pady=5)

        self.entry_botellas = tk.Entry(frm, width=20)
        self.entry_botellas.grid(row=3, column=1, pady=5)

        tk.Button(
            frm,
            text="Registrar entrega",
            width=18,
            bg="#2878D0",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            command=self.registrar_entrega
        ).grid(row=4, column=0, columnspan=3, pady=10)

        ttk.Separator(
            self.panel_izq,
            orient="horizontal"
        ).pack(fill="x", padx=10, pady=10)

    def seccion_reporte(self):
        lbl = tk.Label(
            self.panel_izq,
            text="Reporte por grupo",
            font=("Segoe UI", 14, "bold"),
            bg="#FFFFFF",
            fg="#1D5FBF"
        )
        lbl.pack(pady=(5, 10))

        frm = tk.Frame(self.panel_izq, bg="#FFFFFF")
        frm.pack(padx=15, pady=5, fill="x")

        tk.Label(
            frm,
            text="Selecciona grupo:",
            bg="#FFFFFF",
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w", pady=5)

        self.combo_grupo = ttk.Combobox(
            frm,
            state="readonly",
            width=25
        )
        self.combo_grupo.grid(row=0, column=1, pady=5)

        tk.Button(
            frm,
            text="Generar",
            width=12,
            bg="#496FD8",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            command=self.cargar_tabla_reporte
        ).grid(row=1, column=0, pady=8)

        tk.Button(
            frm,
            text="Exportar CSV",
            width=12,
            bg="#2F80ED",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            command=self.exportar_reporte_csv
        ).grid(row=1, column=1, pady=8)

        tk.Button(
            frm,
            text="Exportar PDF",
            width=27,
            bg="#496FD8",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            command=self.exportar_reporte_pdf
        ).grid(row=2, column=0, columnspan=2, pady=5)

    def seccion_tabla_entregas(self):
        arriba = tk.Frame(self.panel_der, bg="#FFFFFF")
        arriba.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(
            arriba,
            text="Historial de entregas",
            font=("Segoe UI", 14, "bold"),
            bg="#FFFFFF",
            fg="#1D5FBF"
        ).pack(anchor="w")

        columnas = (
            "ID",
            "Matrícula",
            "Nombre",
            "Grupo",
            "Botellas",
            "Fecha"
        )

        self.tree_entregas = ttk.Treeview(
            arriba,
            columns=columnas,
            show="headings",
            height=12
        )

        for col in columnas:
            self.tree_entregas.heading(col, text=col)
            self.tree_entregas.column(
                col,
                anchor="center",
                width=120
            )

        self.tree_entregas.column("Nombre", width=220)
        self.tree_entregas.pack(fill="both", expand=True, pady=8)

        btns = tk.Frame(arriba, bg="#FFFFFF")
        btns.pack(fill="x")

        tk.Button(
            btns,
            text="Eliminar entrega seleccionada",
            bg="#3468C0",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            command=self.eliminar_entrega
        ).pack(side="left", padx=5)

        reporte_frame = tk.Frame(
            self.panel_der,
            bg="#FFFFFF"
        )
        reporte_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        tk.Label(
            reporte_frame,
            text="Reporte por grupo",
            font=("Segoe UI", 14, "bold"),
            bg="#FFFFFF",
            fg="#1D5FBF"
        ).pack(anchor="w")

        cols_rep = (
            "Matrícula",
            "Nombre",
            "Grupo",
            "Total",
            "Pendientes",
            "Avance",
            "Estado"
        )

        self.tree_reporte = ttk.Treeview(
            reporte_frame,
            columns=cols_rep,
            show="headings",
            height=10
        )

        for col in cols_rep:
            self.tree_reporte.heading(col, text=col)
            self.tree_reporte.column(
                col,
                anchor="center",
                width=120
            )

        self.tree_reporte.column("Nombre", width=220)
        self.tree_reporte.pack(fill="both", expand=True, pady=8)

    def registrar_alumno(self):
        matricula = self.entry_matricula.get().strip()
        nombre = self.entry_nombre.get().strip()
        grupo = self.entry_grupo.get().strip()

        if not matricula or not nombre or not grupo:
            messagebox.showwarning(
                "Campos vacíos",
                "Completa matrícula, nombre y grupo."
            )
            return

        conn = self.conectar()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO alumnos (matricula, nombre, grupo) VALUES (?, ?, ?)",
                (matricula, nombre, grupo)
            )

            conn.commit()

            messagebox.showinfo(
                "Éxito",
                "Alumno registrado correctamente."
            )

            self.entry_matricula.delete(0, tk.END)
            self.entry_nombre.delete(0, tk.END)
            self.entry_grupo.delete(0, tk.END)

            self.cargar_grupos_combobox()
            self.cargar_tabla_reporte()
            self.actualizar_resumen_global()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error",
                "La matrícula ya existe."
            )

        finally:
            conn.close()

    def buscar_alumno(self):
        matricula = self.entry_buscar.get().strip()

        if not matricula:
            messagebox.showwarning(
                "Campo vacío",
                "Ingresa una matrícula para buscar."
            )
            return

        conn = self.conectar()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT matricula, nombre, grupo FROM alumnos WHERE matricula = ?",
            (matricula,)
        )

        alumno = cursor.fetchone()
        conn.close()

        if alumno:
            total = self.obtener_total_botellas(matricula)
            pendientes = max(META_BOTELLAS - total, 0)
            avance = min((total / META_BOTELLAS) * 100, 100)

            self.lbl_info_alumno.config(
                text=f"Alumno: {alumno[1]}\nGrupo: {alumno[2]}\nMatrícula: {alumno[0]}"
            )

            self.lbl_avance.config(
                text=f"Entregadas: {total} | Pendientes: {pendientes} | Avance: {avance:.1f}%"
            )

        else:
            self.lbl_info_alumno.config(
                text="Alumno: no encontrado"
            )

            self.lbl_avance.config(
                text=f"Entregadas: 0 | Pendientes: {META_BOTELLAS} | Avance: 0%"
            )

            messagebox.showinfo(
                "Resultado",
                "No se encontró la matrícula."
            )

    def obtener_total_botellas(self, matricula):
        conn = self.conectar()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COALESCE(SUM(botellas), 0) FROM entregas WHERE matricula = ?",
            (matricula,)
        )

        total = cursor.fetchone()[0]
        conn.close()

        return total

    def registrar_entrega(self):
        matricula = self.entry_buscar.get().strip()
        botellas = self.entry_botellas.get().strip()

        if not matricula or not botellas:
            messagebox.showwarning(
                "Campos vacíos",
                "Busca una matrícula e ingresa el número de botellas."
            )
            return

        if not botellas.isdigit():
            messagebox.showerror(
                "Error",
                "El número de botellas debe ser un número entero positivo."
            )
            return

        botellas = int(botellas)

        if botellas <= 0:
            messagebox.showerror(
                "Error",
                "El número de botellas debe ser mayor a 0."
            )
            return

        conn = self.conectar()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT matricula FROM alumnos WHERE matricula = ?",
            (matricula,)
        )

        existe = cursor.fetchone()

        if not existe:
            conn.close()

            messagebox.showerror(
                "Error",
                "La matrícula no está registrada."
            )
            return

        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute(
            "INSERT INTO entregas (matricula, botellas, fecha) VALUES (?, ?, ?)",
            (matricula, botellas, fecha)
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Éxito",
            "Entrega registrada correctamente."
        )

        self.entry_botellas.delete(0, tk.END)

        self.buscar_alumno()
        self.cargar_tabla_entregas()
        self.cargar_tabla_reporte()
        self.actualizar_resumen_global()

    def cargar_tabla_entregas(self):
        for item in self.tree_entregas.get_children():
            self.tree_entregas.delete(item)

        conn = self.conectar()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT e.id, a.matricula, a.nombre, a.grupo, e.botellas, e.fecha
            FROM entregas e
            INNER JOIN alumnos a ON e.matricula = a.matricula
            ORDER BY e.id DESC
        """)

        for fila in cursor.fetchall():
            self.tree_entregas.insert(
                "",
                tk.END,
                values=fila
            )

        conn.close()

    def eliminar_entrega(self):
        seleccionado = self.tree_entregas.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Selecciona",
                "Selecciona una entrega para eliminar."
            )
            return

        item = self.tree_entregas.item(seleccionado[0])
        entrega_id = item["values"][0]

        respuesta = messagebox.askyesno(
            "Confirmar",
            "¿Deseas eliminar la entrega seleccionada?"
        )

        if not respuesta:
            return

        conn = self.conectar()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM entregas WHERE id = ?",
            (entrega_id,)
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Eliminado",
            "Entrega eliminada correctamente."
        )

        self.cargar_tabla_entregas()
        self.cargar_tabla_reporte()
        self.actualizar_resumen_global()

        if self.entry_buscar.get().strip():
            self.buscar_alumno()

    def cargar_grupos_combobox(self):
        conn = self.conectar()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT DISTINCT grupo FROM alumnos ORDER BY grupo"
        )

        grupos = [
            fila[0]
            for fila in cursor.fetchall()
        ]

        conn.close()

        self.combo_grupo["values"] = grupos

        if grupos and not self.combo_grupo.get():
            self.combo_grupo.current(0)

    def cargar_tabla_reporte(self):
        for item in self.tree_reporte.get_children():
            self.tree_reporte.delete(item)

        grupo = self.combo_grupo.get().strip()

        conn = self.conectar()
        cursor = conn.cursor()

        if grupo:
            cursor.execute("""
                SELECT a.matricula, a.nombre, a.grupo,
                       COALESCE(SUM(e.botellas), 0) as total
                FROM alumnos a
                LEFT JOIN entregas e ON a.matricula = e.matricula
                WHERE a.grupo = ?
                GROUP BY a.matricula, a.nombre, a.grupo
                ORDER BY a.nombre
            """, (grupo,))

        else:
            cursor.execute("""
                SELECT a.matricula, a.nombre, a.grupo,
                       COALESCE(SUM(e.botellas), 0) as total
                FROM alumnos a
                LEFT JOIN entregas e ON a.matricula = e.matricula
                GROUP BY a.matricula, a.nombre, a.grupo
                ORDER BY a.grupo, a.nombre
            """)

        resultados = cursor.fetchall()
        conn.close()

        for fila in resultados:
            matricula, nombre, grupo, total = fila

            pendientes = max(META_BOTELLAS - total, 0)
            avance = min((total / META_BOTELLAS) * 100, 100)
            estado = "Cumplido" if total >= META_BOTELLAS else "Pendiente"

            self.tree_reporte.insert(
                "",
                tk.END,
                values=(
                    matricula,
                    nombre,
                    grupo,
                    total,
                    pendientes,
                    f"{avance:.1f}%",
                    estado
                )
            )

    def obtener_datos_reporte(self, grupo):
        conn = self.conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT a.matricula, a.nombre, a.grupo,
                   COALESCE(SUM(e.botellas), 0) AS total
            FROM alumnos a
            LEFT JOIN entregas e ON a.matricula = e.matricula
            WHERE a.grupo = ?
            GROUP BY a.matricula, a.nombre, a.grupo
            ORDER BY a.nombre
        """, (grupo,))
        resultados = cursor.fetchall()
        conn.close()

        datos = []
        for matricula, nombre, grupo_alumno, total in resultados:
            pendientes = max(META_BOTELLAS - total, 0)
            avance = min((total / META_BOTELLAS) * 100, 100)
            estado = "Cumplido" if total >= META_BOTELLAS else "Pendiente"
            datos.append((
                matricula, nombre, grupo_alumno, total,
                pendientes, avance, estado
            ))
        return datos

    def exportar_reporte_csv(self):
        grupo = self.combo_grupo.get().strip()

        if not grupo:
            messagebox.showwarning(
                "Sin grupo",
                "Selecciona un grupo para exportar."
            )
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivo CSV", "*.csv")],
            initialfile=f"reporte_{grupo.replace(' ', '_')}.csv"
        )

        if not ruta:
            return

        datos = self.obtener_datos_reporte(grupo)
        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")

        try:
            with open(ruta, mode="w", newline="", encoding="utf-8-sig") as archivo:
                writer = csv.writer(archivo)
                writer.writerow(["PLANETPET | REPORTE DE RECOLECCIÓN PET"])
                writer.writerow(["Grupo", grupo])
                writer.writerow(["Fecha de generación", fecha])
                writer.writerow(["Meta por alumno", f"{META_BOTELLAS} botellas"])
                writer.writerow([])
                writer.writerow([
                    "Matrícula", "Nombre del alumno", "Grupo",
                    "Botellas recolectadas", "Botellas pendientes",
                    "Avance (%)", "Estado"
                ])

                for fila in datos:
                    matricula, nombre, grupo_alumno, total, pendientes, avance, estado = fila
                    writer.writerow([
                        matricula, nombre, grupo_alumno, total,
                        pendientes, f"{avance:.1f}", estado
                    ])

                writer.writerow([])
                writer.writerow(["Total de alumnos", len(datos)])
                writer.writerow([
                    "Botellas recolectadas en el grupo",
                    sum(fila[3] for fila in datos)
                ])
                writer.writerow([
                    "Alumnos que cumplieron la meta",
                    sum(1 for fila in datos if fila[3] >= META_BOTELLAS)
                ])

            messagebox.showinfo(
                "Exportación completada",
                "El reporte CSV se guardó correctamente."
            )
        except OSError as error:
            messagebox.showerror(
                "Error al guardar",
                f"No se pudo crear el archivo CSV.\n{error}"
            )

    def exportar_reporte_pdf(self):
        grupo = self.combo_grupo.get().strip()

        if not grupo:
            messagebox.showwarning(
                "Sin grupo",
                "Selecciona un grupo antes de exportar el reporte."
            )
            return

        ruta = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Documento PDF", "*.pdf")],
            initialfile=f"reporte_{grupo.replace(' ', '_')}.pdf"
        )

        if not ruta:
            return

        datos = self.obtener_datos_reporte(grupo)

        try:
            self.escribir_pdf_tabla(ruta, grupo, datos)
            messagebox.showinfo(
                "PDF exportado",
                f"El reporte del grupo {grupo} se guardó correctamente."
            )
        except OSError as error:
            messagebox.showerror(
                "Error al guardar",
                f"No se pudo crear el PDF.\n{error}"
            )

    @staticmethod
    def texto_pdf(texto):
        texto = str(texto).encode("cp1252", errors="replace")
        texto = texto.replace(b"\\", b"\\\\")
        texto = texto.replace(b"(", b"\\(")
        texto = texto.replace(b")", b"\\)")
        return b"(" + texto + b")"

    def escribir_pdf_tabla(self, ruta, grupo, datos):
        ancho_pagina = 842
        alto_pagina = 595
        margen = 38
        filas_por_pagina = 18
        bloques = [
            datos[inicio:inicio + filas_por_pagina]
            for inicio in range(0, len(datos), filas_por_pagina)
        ]
        if not bloques:
            bloques = [[]]

        contenidos = []

        for numero_pagina, filas in enumerate(bloques, start=1):
            comandos = []

            def rect(x, y, ancho, alto, color):
                r, g, b = color
                comandos.append(
                    f"{r} {g} {b} rg {x} {y} {ancho} {alto} re f"
                )

            def linea(x1, y1, x2, y2, color=(0.78, 0.85, 0.94)):
                r, g, b = color
                comandos.append(
                    f"{r} {g} {b} RG 0.6 w {x1} {y1} m {x2} {y2} l S"
                )

            def texto(x, y, valor, tam=9, fuente="F1", color=(0.12, 0.20, 0.34)):
                r, g, b = color
                cadena = self.texto_pdf(valor).decode("latin-1")
                comandos.append(
                    f"{r} {g} {b} rg BT /{fuente} {tam} Tf "
                    f"1 0 0 1 {x} {y} Tm {cadena} Tj ET"
                )

            rect(0, alto_pagina - 112, ancho_pagina, 112, (0.08, 0.28, 0.62))
            texto(margen, 548, "PLANETPET", 23, "F2", (1, 1, 1))
            texto(margen, 526, "Sistema de recolección de botellas PET", 11, "F1", (0.86, 0.92, 0.99))
            texto(margen, 493, "REPORTE DE RECOLECCIÓN", 15, "F2", (0.08, 0.28, 0.62))
            texto(margen, 473, f"Grupo: {grupo}", 10, "F2")
            texto(300, 473, f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}", 9)
            texto(590, 473, f"Meta: {META_BOTELLAS} botellas por alumno", 9)

            columnas = [
                ("Matrícula", 82),
                ("Nombre del alumno", 245),
                ("Grupo", 75),
                ("Recolectadas", 105),
                ("Pendientes", 100),
                ("Avance", 75),
                ("Estado", 84)
            ]
            x = margen
            y_cabecera = 438
            alto_fila = 23
            ancho_tabla = sum(ancho for _, ancho in columnas)

            rect(x, y_cabecera, ancho_tabla, alto_fila, (0.12, 0.38, 0.76))
            posicion = x
            for titulo, ancho in columnas:
                texto(posicion + 7, y_cabecera + 8, titulo, 8, "F2", (1, 1, 1))
                posicion += ancho

            y = y_cabecera - alto_fila
            if not filas:
                rect(x, y, ancho_tabla, alto_fila, (0.93, 0.96, 1))
                texto(x + 10, y + 8, "No hay alumnos registrados en este grupo.", 9)
                y -= alto_fila
            else:
                for indice, fila in enumerate(filas):
                    matricula, nombre, grupo_alumno, total, pendientes, avance, estado = fila
                    fondo = (0.90, 0.94, 0.99) if indice % 2 == 0 else (1, 1, 1)
                    rect(x, y, ancho_tabla, alto_fila, fondo)

                    valores = [
                        matricula, nombre[:35], grupo_alumno, total,
                        pendientes, f"{avance:.1f}%", estado
                    ]
                    posicion = x
                    for col_index, ((titulo, ancho), valor) in enumerate(zip(columnas, valores)):
                        color = (0.08, 0.34, 0.72) if estado == "Cumplido" and titulo == "Estado" else (0.22, 0.48, 0.82) if titulo == "Estado" else (0.12, 0.20, 0.34)
                        texto(posicion + 7, y + 8, valor, 8, "F2" if titulo == "Estado" else "F1", color)
                        posicion += ancho
                    linea(x, y, x + ancho_tabla, y)
                    y -= alto_fila

            linea(x, y_cabecera + alto_fila, x + ancho_tabla, y_cabecera + alto_fila)
            linea(x, y, x + ancho_tabla, y)

            total_botellas = sum(fila[3] for fila in datos)
            alumnos_cumplidos = sum(1 for fila in datos if fila[3] >= META_BOTELLAS)
            texto(margen, 105, f"Alumnos del grupo: {len(datos)}", 10, "F2")
            texto(230, 105, f"Botellas recolectadas: {total_botellas}", 10, "F2")
            texto(490, 105, f"Meta cumplida: {alumnos_cumplidos}", 10, "F2")
            rect(margen, 72, ancho_tabla, 1, (0.72, 0.82, 0.94))
            texto(margen, 55, "PlanetPET | Reciclaje, participación y cuidado del ambiente", 8, "F1", (0.28, 0.38, 0.55))
            texto(ancho_pagina - 100, 55, f"Página {numero_pagina}", 8, "F1", (0.28, 0.38, 0.55))

            contenidos.append("\n".join(comandos).encode("latin-1"))

        objetos = [b"<< /Type /Catalog /Pages 2 0 R >>"]
        referencias = []
        for i in range(len(contenidos)):
            referencias.append(f"{3 + i * 2} 0 R")
        objetos.append(
            f"<< /Type /Pages /Kids [{' '.join(referencias)}] /Count {len(contenidos)} >>".encode("ascii")
        )

        for i, contenido in enumerate(contenidos):
            numero_pagina = 3 + i * 2
            numero_flujo = numero_pagina + 1
            objetos.append(
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {ancho_pagina} {alto_pagina}] "
                f"/Resources << /Font << /F1 {3 + 2 * len(contenidos)} 0 R "
                f"/F2 {4 + 2 * len(contenidos)} 0 R >> >> /Contents {numero_flujo} 0 R >>".encode("ascii")
            )
            objetos.append(
                b"<< /Length " + str(len(contenido)).encode("ascii") +
                b" >>\nstream\n" + contenido + b"\nendstream"
            )

        objetos.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
        objetos.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")

        documento = bytearray(b"%PDF-1.4\n%PlanetPET\n")
        posiciones = [0]
        for numero, objeto in enumerate(objetos, start=1):
            posiciones.append(len(documento))
            documento.extend(f"{numero} 0 obj\n".encode("ascii"))
            documento.extend(objeto)
            documento.extend(b"\nendobj\n")

        posicion_xref = len(documento)
        documento.extend(f"xref\n0 {len(posiciones)}\n".encode("ascii"))
        documento.extend(b"0000000000 65535 f \n")
        for posicion in posiciones[1:]:
            documento.extend(f"{posicion:010d} 00000 n \n".encode("ascii"))
        documento.extend(
            f"trailer\n<< /Size {len(posiciones)} /Root 1 0 R >>\n"
            f"startxref\n{posicion_xref}\n%%EOF".encode("ascii")
        )

        with open(ruta, "wb") as archivo:
            archivo.write(documento)

    def limpiar_formulario_alumno(self):
        self.entry_matricula.delete(0, tk.END)
        self.entry_nombre.delete(0, tk.END)
        self.entry_grupo.delete(0, tk.END)
        self.entry_matricula.focus_set()


if __name__ == "__main__":
    root = tk.Tk()
    app = PlanetPETApp(root)
    root.mainloop()