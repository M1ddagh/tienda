# Gestor de Tareas Avanzado (MVC + Lista Doblemente Enlazada Manual)

## Estructura de carpetas

```
gestor_tareas/
│
├── main.py            # Punto de entrada de la aplicación (arranca la GUI)
├── model.py            # MODELO: Enum Prioridad/Estado, Nodo Tarea, ListaDobleTareas, persistencia JSON
├── view.py             # VISTA: interfaz gráfica con tkinter/ttk (formulario + Treeview + botones)
├── controller.py        # CONTROLADOR: conecta la Vista con el Modelo, maneja eventos
├── datos/
│   └── tareas.json      # Archivo de persistencia (se crea/actualiza al guardar)
└── README.md            # Este archivo
```

## Cómo ejecutar

```bash
cd gestor_tareas
python main.py
```

## Resumen de la arquitectura MVC

- **Modelo (`model.py`)**: contiene TODA la lógica de datos y de la estructura
  de datos (la Lista Doblemente Enlazada). No sabe nada de tkinter ni de
  cómo se muestran los datos en pantalla.
- **Vista (`view.py`)**: contiene ÚNICAMENTE los widgets de tkinter/ttk y
  métodos para leer/mostrar información. No contiene lógica de negocio ni
  conoce la estructura interna de la lista enlazada.
- **Controlador (`controller.py`)**: es el "pegamento" entre ambos. Escucha
  los eventos de los botones de la Vista, invoca los métodos correspondientes
  del Modelo (insertar, eliminar, marcar completada, guardar/cargar JSON) y
  luego le pide a la Vista que se refresque.

## Nota didáctica sobre la Lista Doblemente Enlazada

La clase `ListaDobleTareas` (en `model.py`) **no utiliza `list` de Python
como contenedor principal**. Cada `Tarea` es un nodo con punteros propios
`anterior` y `siguiente`, y la lista mantiene únicamente referencias a
`cabeza` y `cola`. Todo recorrido (búsqueda, eliminación, inserción
ordenada, exportación) se hace manualmente nodo por nodo usando esos
punteros, tal como se pide en un curso de Estructuras de Datos.

La única excepción documentada es un `list` **auxiliar y temporal** usado
exclusivamente para poder serializar a JSON (la librería estándar `json`
solo sabe escribir listas/diccionarios nativos de Python) — esto está
explicado con un comentario en el propio código, en el método
`a_lista_diccionarios`.
