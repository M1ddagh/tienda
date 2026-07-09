"""
main.py
=======

Punto de entrada de la aplicación "Gestor de Tareas Avanzado".

Se encarga únicamente de:
    1. Crear la ventana principal de tkinter.
    2. Instanciar la Vista (`VistaGestorTareas`).
    3. Instanciar el Controlador (`ControladorGestorTareas`), que a su
       vez crea el Modelo (`ListaDobleTareas`) y conecta todo.
    4. Arrancar el bucle principal de eventos de tkinter.
"""

from __future__ import annotations

import tkinter as tk

from controller import ControladorGestorTareas
from view import VistaGestorTareas


def iniciar_aplicacion() -> None:
    """Crea la ventana principal y arranca el Gestor de Tareas Avanzado."""
    raiz = tk.Tk()
    vista = VistaGestorTareas(raiz)
    ControladorGestorTareas(vista)  # El controlador conecta Vista y Modelo.
    raiz.mainloop()


if __name__ == "__main__":
    iniciar_aplicacion()
