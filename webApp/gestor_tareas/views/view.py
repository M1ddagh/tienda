"""
view.py
=======

Este módulo implementa la **Vista** del patrón MVC para el "Gestor de
Tareas Avanzado". Contiene únicamente widgets de `tkinter`/`ttk` y
métodos para leer/mostrar información en pantalla.

Principio de diseño importante: la Vista **no conoce** la estructura de
datos interna (la Lista Doblemente Enlazada) ni contiene lógica de
negocio. Solo sabe:
    - Cómo dibujar el formulario y la tabla (`Treeview`).
    - Cómo leer lo que el usuario escribió en el formulario.
    - Cómo mostrar una lista de tareas ya preparada por el Controlador.
    - Cómo delegar los eventos de los botones al Controlador (mediante
      callbacks que el Controlador registra con `asignar_comando_*`).
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, Callable, Dict, Iterable, List, Optional

from model import Estado, Prioridad, Tarea


class VistaGestorTareas:
    """
    Vista principal de la aplicación: construye toda la interfaz gráfica.

    Attributes:
        raiz (tk.Tk): Ventana principal de la aplicación.
        entrada_titulo (ttk.Entry): Campo de texto para el título.
        texto_descripcion (tk.Text): Área de texto para la descripción.
        combo_prioridad (ttk.Combobox): Selector de prioridad (Alta/Media/Baja).
        tabla_tareas (ttk.Treeview): Tabla que muestra las tareas actuales.
        boton_agregar (ttk.Button): Botón para registrar una nueva tarea.
        boton_eliminar (ttk.Button): Botón para eliminar la tarea seleccionada.
        boton_completar (ttk.Button): Botón para marcar la tarea como completada.
        boton_guardar (ttk.Button): Botón para guardar en JSON.
        boton_cargar (ttk.Button): Botón para cargar desde JSON.
    """

    # Mapeo de prioridad -> color de fondo, para dar una pista visual
    # rápida en la tabla (esto es puramente estético, propio de la Vista).
    _COLORES_PRIORIDAD: Dict[str, str] = {
        "Alta": "#f8d7da",
        "Media": "#fff3cd",
        "Baja": "#d4edda",
    }

    def __init__(self, raiz: tk.Tk) -> None:
        """
        Construye todos los widgets de la interfaz gráfica.

        Args:
            raiz: Instancia de la ventana principal `tk.Tk` (creada en
                `main.py` y compartida con el Controlador).
        """
        self.raiz = raiz
        self.raiz.title("Gestor de Tareas Avanzado - Lista Doblemente Enlazada")
        self.raiz.geometry("980x600")
        self.raiz.minsize(860, 540)

        self._configurar_estilo()
        self._construir_formulario()
        self._construir_tabla()
        self._construir_barra_botones()

    # ------------------------------------------------------------------
    # Construcción de la interfaz
    # ------------------------------------------------------------------

    def _configurar_estilo(self) -> None:
        """Define una paleta y tipografía moderna y limpia con `ttk.Style`."""
        estilo = ttk.Style(self.raiz)
        # 'clam' permite personalizar colores; es más flexible que el
        # tema por defecto en la mayoría de sistemas operativos.
        estilo.theme_use("clam")

        color_fondo = "#f4f6f9"
        color_primario = "#2f6fed"
        color_texto = "#1f2933"

        self.raiz.configure(bg=color_fondo)

        estilo.configure("TFrame", background=color_fondo)
        estilo.configure(
            "TLabel", background=color_fondo, foreground=color_texto,
            font=("Segoe UI", 10),
        )
        estilo.configure(
            "Titulo.TLabel", font=("Segoe UI", 15, "bold"),
            background=color_fondo, foreground=color_texto,
        )
        estilo.configure(
            "TButton", font=("Segoe UI", 10, "bold"), padding=8,
        )
        estilo.configure(
            "Accion.TButton", background=color_primario, foreground="white",
        )
        estilo.map(
            "Accion.TButton",
            background=[("active", "#1d54c4")],
        )
        estilo.configure(
            "Treeview", font=("Segoe UI", 10), rowheight=28,
            background="white", fieldbackground="white",
        )
        estilo.configure(
            "Treeview.Heading", font=("Segoe UI", 10, "bold"),
        )

    def _construir_formulario(self) -> None:
        """Crea el formulario de registro de tareas (título, descripción, prioridad)."""
        marco_formulario = ttk.Frame(self.raiz, padding=15)
        marco_formulario.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(
            marco_formulario, text="Registrar nueva tarea", style="Titulo.TLabel"
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))

        # --- Título ---
        ttk.Label(marco_formulario, text="Título:").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=4
        )
        self.entrada_titulo = ttk.Entry(marco_formulario, width=35)
        self.entrada_titulo.grid(row=1, column=1, sticky="w", pady=4)

        # --- Prioridad ---
        ttk.Label(marco_formulario, text="Prioridad:").grid(
            row=1, column=2, sticky="w", padx=(20, 8), pady=4
        )
        self.combo_prioridad = ttk.Combobox(
            marco_formulario,
            values=[str(prioridad) for prioridad in Prioridad],
            state="readonly",
            width=15,
        )
        self.combo_prioridad.current(1)  # Por defecto: Media.
        self.combo_prioridad.grid(row=1, column=3, sticky="w", pady=4)

        # --- Descripción ---
        ttk.Label(marco_formulario, text="Descripción:").grid(
            row=2, column=0, sticky="nw", padx=(0, 8), pady=4
        )
        self.texto_descripcion = tk.Text(
            marco_formulario, width=60, height=3, font=("Segoe UI", 10),
            wrap="word", relief="solid", borderwidth=1,
        )
        self.texto_descripcion.grid(
            row=2, column=1, columnspan=3, sticky="w", pady=4
        )

        # --- Botón agregar ---
        self.boton_agregar = ttk.Button(
            marco_formulario, text="➕ Agregar tarea", style="Accion.TButton"
        )
        self.boton_agregar.grid(row=3, column=3, sticky="e", pady=(10, 0))

    def _construir_tabla(self) -> None:
        """Crea el `ttk.Treeview` que muestra las tareas actuales."""
        marco_tabla = ttk.Frame(self.raiz, padding=(15, 0, 15, 10))
        marco_tabla.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        columnas = ("id", "titulo", "descripcion", "prioridad", "estado")
        self.tabla_tareas = ttk.Treeview(
            marco_tabla, columns=columnas, show="headings", selectmode="browse"
        )

        encabezados = {
            "id": ("ID", 50),
            "titulo": ("Título", 160),
            "descripcion": ("Descripción", 340),
            "prioridad": ("Prioridad", 100),
            "estado": ("Estado", 110),
        }
        for clave, (texto, ancho) in encabezados.items():
            self.tabla_tareas.heading(clave, text=texto)
            self.tabla_tareas.column(clave, width=ancho, anchor="w")

        # Colores de fila según prioridad (solo estética, no lógica de negocio).
        for nombre_prioridad, color in self._COLORES_PRIORIDAD.items():
            self.tabla_tareas.tag_configure(
                f"prioridad_{nombre_prioridad}", background=color
            )
        self.tabla_tareas.tag_configure(
            "completada", foreground="#6c757d", font=("Segoe UI", 10, "overstrike")
        )

        barra_scroll = ttk.Scrollbar(
            marco_tabla, orient="vertical", command=self.tabla_tareas.yview
        )
        self.tabla_tareas.configure(yscrollcommand=barra_scroll.set)

        self.tabla_tareas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        barra_scroll.pack(side=tk.LEFT, fill=tk.Y)

    def _construir_barra_botones(self) -> None:
        """Crea la barra inferior con las acciones sobre la tarea seleccionada."""
        marco_botones = ttk.Frame(self.raiz, padding=(15, 0, 15, 15))
        marco_botones.pack(side=tk.BOTTOM, fill=tk.X)

        self.boton_completar = ttk.Button(
            marco_botones, text="✔ Marcar completada"
        )
        self.boton_completar.pack(side=tk.LEFT, padx=(0, 8))

        self.boton_eliminar = ttk.Button(
            marco_botones, text="🗑 Eliminar seleccionada"
        )
        self.boton_eliminar.pack(side=tk.LEFT, padx=(0, 8))

        self.boton_guardar = ttk.Button(
            marco_botones, text="💾 Guardar en JSON"
        )
        self.boton_guardar.pack(side=tk.RIGHT, padx=(8, 0))

        self.boton_cargar = ttk.Button(
            marco_botones, text="📂 Cargar desde JSON"
        )
        self.boton_cargar.pack(side=tk.RIGHT)

    # ------------------------------------------------------------------
    # Registro de comandos (el Controlador conecta aquí sus manejadores)
    # ------------------------------------------------------------------

    def asignar_comando_agregar(self, callback: Callable[[], None]) -> None:
        """Registra la función que se ejecutará al presionar 'Agregar tarea'."""
        self.boton_agregar.configure(command=callback)

    def asignar_comando_eliminar(self, callback: Callable[[], None]) -> None:
        """Registra la función que se ejecutará al presionar 'Eliminar'."""
        self.boton_eliminar.configure(command=callback)

    def asignar_comando_completar(self, callback: Callable[[], None]) -> None:
        """Registra la función que se ejecutará al presionar 'Marcar completada'."""
        self.boton_completar.configure(command=callback)

    def asignar_comando_guardar(self, callback: Callable[[], None]) -> None:
        """Registra la función que se ejecutará al presionar 'Guardar en JSON'."""
        self.boton_guardar.configure(command=callback)

    def asignar_comando_cargar(self, callback: Callable[[], None]) -> None:
        """Registra la función que se ejecutará al presionar 'Cargar desde JSON'."""
        self.boton_cargar.configure(command=callback)

    # ------------------------------------------------------------------
    # Lectura de datos del formulario
    # ------------------------------------------------------------------

    def obtener_datos_formulario(self) -> Dict[str, str]:
        """
        Lee los valores actuales del formulario de registro.

        Returns:
            Diccionario con las claves `titulo`, `descripcion` y
            `prioridad` (esta última como el nombre en mayúsculas del
            miembro del Enum, por ejemplo `"ALTA"`).
        """
        titulo = self.entrada_titulo.get().strip()
        descripcion = self.texto_descripcion.get("1.0", tk.END).strip()
        texto_prioridad = self.combo_prioridad.get().strip().upper()
        return {
            "titulo": titulo,
            "descripcion": descripcion,
            "prioridad": texto_prioridad,
        }

    def limpiar_formulario(self) -> None:
        """Vacía los campos del formulario tras registrar una tarea."""
        self.entrada_titulo.delete(0, tk.END)
        self.texto_descripcion.delete("1.0", tk.END)
        self.combo_prioridad.current(1)
        self.entrada_titulo.focus_set()

    def obtener_id_seleccionado(self) -> Optional[int]:
        """
        Obtiene el ID de la tarea actualmente seleccionada en la tabla.

        Returns:
            El id (entero) de la tarea seleccionada, o `None` si no hay
            ninguna fila seleccionada.
        """
        seleccion = self.tabla_tareas.selection()
        if not seleccion:
            return None
        item = self.tabla_tareas.item(seleccion[0])
        return int(item["values"][0])

    # ------------------------------------------------------------------
    # Actualización de la tabla
    # ------------------------------------------------------------------

    def actualizar_tabla(self, tareas: Iterable[Tarea]) -> None:
        """
        Refresca por completo el `Treeview` con la lista de tareas dada.

        La Vista recibe aquí un iterable ya recorrido por el Controlador
        (que internamente usa el iterador manual de `ListaDobleTareas`);
        la Vista no necesita saber nada sobre nodos ni punteros.

        Args:
            tareas: Iterable de instancias `Tarea` en el orden en que
                deben mostrarse.
        """
        for fila in self.tabla_tareas.get_children():
            self.tabla_tareas.delete(fila)

        for tarea in tareas:
            etiquetas: List[str] = [f"prioridad_{str(tarea.prioridad)}"]
            if tarea.estado == Estado.COMPLETADA:
                etiquetas.append("completada")

            self.tabla_tareas.insert(
                "",
                tk.END,
                values=(
                    tarea.id_tarea,
                    tarea.titulo,
                    tarea.descripcion,
                    str(tarea.prioridad),
                    str(tarea.estado),
                ),
                tags=tuple(etiquetas),
            )

    # ------------------------------------------------------------------
    # Mensajes al usuario
    # ------------------------------------------------------------------

    def mostrar_info(self, titulo: str, mensaje: str) -> None:
        """Muestra un cuadro de diálogo informativo."""
        messagebox.showinfo(titulo, mensaje)

    def mostrar_advertencia(self, titulo: str, mensaje: str) -> None:
        """Muestra un cuadro de diálogo de advertencia."""
        messagebox.showwarning(titulo, mensaje)

    def mostrar_error(self, titulo: str, mensaje: str) -> None:
        """Muestra un cuadro de diálogo de error."""
        messagebox.showerror(titulo, mensaje)

    def confirmar_accion(self, titulo: str, mensaje: str) -> bool:
        """
        Muestra un cuadro de diálogo de confirmación (Sí/No).

        Returns:
            `True` si el usuario confirma, `False` en caso contrario.
        """
        return messagebox.askyesno(titulo, mensaje)
