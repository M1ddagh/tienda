"""
controller.py
=============

Este módulo implementa el **Controlador** del patrón MVC para el "Gestor
de Tareas Avanzado".

El Controlador es la clase mediadora entre la Vista (`view.py`) y el
Modelo (`model.py`):
    1. Captura los eventos de los botones de la Vista (por medio de los
       métodos `asignar_comando_*` que expone `VistaGestorTareas`).
    2. Ejecuta las operaciones correspondientes sobre la
       `ListaDobleTareas` (insertar ordenado, eliminar por id, marcar
       como completada, guardar/cargar JSON).
    3. Le ordena a la Vista que se refresque (`actualizar_tabla`) y
       muestra mensajes de éxito/error al usuario.

De esta forma, ni la Vista conoce la lógica de negocio, ni el Modelo
conoce nada sobre tkinter: toda la coordinación vive aquí.
"""

from __future__ import annotations

import os
from typing import Optional

from model import Estado, ListaDobleTareas, Prioridad, Tarea
from view import VistaGestorTareas

# Ruta por defecto donde se persisten las tareas en formato JSON.
RUTA_ARCHIVO_JSON: str = os.path.join("datos", "tareas.json")


class ControladorGestorTareas:
    """
    Controlador principal de la aplicación.

    Attributes:
        vista (VistaGestorTareas): Referencia a la Vista (GUI).
        modelo (ListaDobleTareas): Referencia al Modelo (Lista Doblemente
            Enlazada con las tareas).
        ruta_archivo (str): Ruta del archivo JSON usado para persistencia.
    """

    def __init__(
        self,
        vista: VistaGestorTareas,
        modelo: Optional[ListaDobleTareas] = None,
        ruta_archivo: str = RUTA_ARCHIVO_JSON,
    ) -> None:
        """
        Inicializa el Controlador, conecta los eventos de la Vista y
        realiza la carga inicial de datos desde el archivo JSON.

        Args:
            vista: Instancia de `VistaGestorTareas` ya construida.
            modelo: Instancia de `ListaDobleTareas` a utilizar. Si no se
                provee, se crea una nueva lista vacía.
            ruta_archivo: Ruta del archivo `.json` usado para guardar y
                cargar las tareas.
        """
        self.vista = vista
        self.modelo = modelo if modelo is not None else ListaDobleTareas()
        self.ruta_archivo = ruta_archivo

        self._conectar_eventos()
        self._cargar_datos_iniciales()
        self._refrescar_vista()

    # ------------------------------------------------------------------
    # Conexión de eventos (Vista -> Controlador)
    # ------------------------------------------------------------------

    def _conectar_eventos(self) -> None:
        """Registra en la Vista los manejadores de cada botón."""
        self.vista.asignar_comando_agregar(self.manejar_agregar_tarea)
        self.vista.asignar_comando_eliminar(self.manejar_eliminar_tarea)
        self.vista.asignar_comando_completar(self.manejar_marcar_completada)
        self.vista.asignar_comando_guardar(self.manejar_guardar_json)
        self.vista.asignar_comando_cargar(self.manejar_cargar_json)

    # ------------------------------------------------------------------
    # Carga inicial (al arrancar la aplicación)
    # ------------------------------------------------------------------

    def _cargar_datos_iniciales(self) -> None:
        """
        Intenta cargar las tareas guardadas previamente en JSON.

        Si el archivo no existe (por ejemplo, primera ejecución del
        programa), se captura la excepción `FileNotFoundError` y se
        continúa con una lista vacía, sin interrumpir el arranque de la
        aplicación.
        """
        try:
            self.modelo.cargar_desde_json(self.ruta_archivo)
        except FileNotFoundError:
            # Es un escenario esperado en el primer arranque: no hay
            # nada que cargar todavía. Se informa de forma discreta.
            print(
                "[Info] No se encontró un archivo de tareas previo. "
                "Se inicia con una lista vacía."
            )
        except ValueError as error:
            # El archivo existe pero está corrupto o mal formado.
            self.vista.mostrar_error(
                "Error al cargar tareas",
                f"El archivo de tareas existente no pudo leerse:\n{error}\n\n"
                "Se continuará con una lista de tareas vacía.",
            )

    # ------------------------------------------------------------------
    # Manejadores de eventos de la Vista
    # ------------------------------------------------------------------

    def manejar_agregar_tarea(self) -> None:
        """
        Maneja el evento del botón "Agregar tarea".

        Lee los datos del formulario, valida que el título no esté
        vacío, crea un nuevo nodo `Tarea` y lo inserta de forma ordenada
        por prioridad en la `ListaDobleTareas`. Finalmente refresca la
        tabla y limpia el formulario.
        """
        datos = self.vista.obtener_datos_formulario()

        if not datos["titulo"]:
            self.vista.mostrar_advertencia(
                "Campo obligatorio",
                "El título de la tarea no puede estar vacío.",
            )
            return

        try:
            prioridad = Prioridad[datos["prioridad"]]
        except KeyError:
            self.vista.mostrar_error(
                "Prioridad inválida",
                "Debe seleccionar una prioridad válida (Alta, Media o Baja).",
            )
            return

        nueva_tarea = Tarea(
            id_tarea=self.modelo.siguiente_id,
            titulo=datos["titulo"],
            descripcion=datos["descripcion"],
            prioridad=prioridad,
            estado=Estado.PENDIENTE,
        )

        self.modelo.insertar_ordenado_por_prioridad(nueva_tarea)
        self.modelo.siguiente_id += 1

        self.vista.limpiar_formulario()
        self._refrescar_vista()
        self.vista.mostrar_info(
            "Tarea registrada",
            f"La tarea '{nueva_tarea.titulo}' fue agregada correctamente.",
        )

    def manejar_eliminar_tarea(self) -> None:
        """
        Maneja el evento del botón "Eliminar seleccionada".

        Obtiene el id de la tarea seleccionada en la tabla, pide
        confirmación al usuario y, de confirmarse, la elimina de la
        `ListaDobleTareas` reconectando los punteros de sus vecinos.
        """
        id_tarea = self.vista.obtener_id_seleccionado()
        if id_tarea is None:
            self.vista.mostrar_advertencia(
                "Ninguna tarea seleccionada",
                "Seleccione una tarea de la tabla para poder eliminarla.",
            )
            return

        confirmar = self.vista.confirmar_accion(
            "Confirmar eliminación",
            f"¿Está seguro de eliminar la tarea con ID {id_tarea}? "
            "Esta acción no se puede deshacer.",
        )
        if not confirmar:
            return

        eliminada = self.modelo.eliminar_por_id(id_tarea)
        if eliminada:
            self._refrescar_vista()
            self.vista.mostrar_info(
                "Tarea eliminada", f"La tarea con ID {id_tarea} fue eliminada."
            )
        else:
            self.vista.mostrar_error(
                "No encontrada",
                f"No se encontró ninguna tarea con ID {id_tarea}.",
            )

    def manejar_marcar_completada(self) -> None:
        """
        Maneja el evento del botón "Marcar completada".

        Obtiene el id de la tarea seleccionada y actualiza su estado a
        `Estado.COMPLETADA` dentro del Modelo.
        """
        id_tarea = self.vista.obtener_id_seleccionado()
        if id_tarea is None:
            self.vista.mostrar_advertencia(
                "Ninguna tarea seleccionada",
                "Seleccione una tarea de la tabla para marcarla como completada.",
            )
            return

        actualizada = self.modelo.marcar_como_completada(id_tarea)
        if actualizada:
            self._refrescar_vista()
        else:
            self.vista.mostrar_error(
                "No encontrada",
                f"No se encontró ninguna tarea con ID {id_tarea}.",
            )

    def manejar_guardar_json(self) -> None:
        """
        Maneja el evento del botón "Guardar en JSON".

        Delega en el Modelo la exportación de la lista doblemente
        enlazada al archivo JSON configurado, manejando cualquier error
        de escritura en disco.
        """
        try:
            self.modelo.guardar_en_json(self.ruta_archivo)
            self.vista.mostrar_info(
                "Guardado exitoso",
                f"Las tareas se guardaron correctamente en:\n{self.ruta_archivo}",
            )
        except OSError as error:
            self.vista.mostrar_error(
                "Error al guardar",
                f"No se pudo guardar el archivo:\n{error}",
            )

    def manejar_cargar_json(self) -> None:
        """
        Maneja el evento del botón "Cargar desde JSON".

        Pide confirmación (ya que la carga reemplaza la lista actual en
        memoria), y delega en el Modelo la reconstrucción de la lista
        doblemente enlazada a partir del archivo JSON.
        """
        confirmar = self.vista.confirmar_accion(
            "Confirmar carga",
            "Esto reemplazará las tareas actuales en pantalla por las "
            "guardadas en el archivo. ¿Desea continuar?",
        )
        if not confirmar:
            return

        try:
            self.modelo.cargar_desde_json(self.ruta_archivo)
            self._refrescar_vista()
            self.vista.mostrar_info(
                "Carga exitosa",
                f"Las tareas se cargaron correctamente desde:\n{self.ruta_archivo}",
            )
        except FileNotFoundError:
            self.vista.mostrar_advertencia(
                "Archivo no encontrado",
                f"Todavía no existe el archivo '{self.ruta_archivo}'. "
                "Guarde tareas primero para poder cargarlas luego.",
            )
        except ValueError as error:
            self.vista.mostrar_error(
                "Error al cargar",
                f"El archivo de tareas está corrupto o mal formado:\n{error}",
            )

    # ------------------------------------------------------------------
    # Utilidades internas
    # ------------------------------------------------------------------

    def _refrescar_vista(self) -> None:
        """
        Le pide a la Vista que redibuje la tabla con el estado actual
        del Modelo.

        El recorrido de `self.modelo` usa el iterador manual definido en
        `ListaDobleTareas.__iter__`, por lo que la Vista jamás accede
        directamente a los punteros `siguiente`/`anterior` de los nodos.
        """
        self.vista.actualizar_tabla(self.modelo)
