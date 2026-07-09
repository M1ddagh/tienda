"""
model.py
========

Este módulo implementa el **Modelo** del patrón MVC para el "Gestor de
Tareas Avanzado". Contiene:

    1. Los `Enum` de dominio: `Prioridad` y `Estado`.
    2. La clase `Tarea`, que funciona como **Nodo** de la lista doblemente
       enlazada (tiene punteros `anterior` y `siguiente`) y a la vez
       almacena los datos propios del negocio (id, título, descripción,
       prioridad, estado).
    3. La clase `ListaDobleTareas`, que implementa manualmente una Lista
       Doblemente Enlazada (sin usar `list`/`[]` de Python como
       contenedor principal de los datos) con operaciones de inserción,
       búsqueda, eliminación y persistencia en JSON.

Este módulo es completamente independiente de la interfaz gráfica: no
importa `tkinter` ni conoce cómo se muestran los datos en pantalla. Esto
respeta el principio de separación de responsabilidades del patrón MVC.
"""

from __future__ import annotations

import json
import os
from enum import Enum
from typing import Any, Dict, Iterator, List, Optional


class Prioridad(Enum):
    """
    Enum que representa los niveles de prioridad que puede tener una tarea.

    Se le asigna un valor numérico a cada miembro para poder comparar
    prioridades fácilmente (a menor número, mayor urgencia). Esto es lo
    que permite implementar la inserción ordenada dentro de la lista
    doblemente enlazada.

    Miembros:
        ALTA: Máxima urgencia (valor 1).
        MEDIA: Urgencia intermedia (valor 2).
        BAJA: Menor urgencia (valor 3).
    """

    ALTA = 1
    MEDIA = 2
    BAJA = 3

    def __str__(self) -> str:
        """Devuelve una representación legible en español para la GUI."""
        return self.name.capitalize()


class Estado(Enum):
    """
    Enum que representa el estado de una tarea dentro del sistema.

    Miembros:
        PENDIENTE: La tarea todavía no ha sido completada.
        COMPLETADA: La tarea ya fue finalizada por el usuario.
    """

    PENDIENTE = "Pendiente"
    COMPLETADA = "Completada"

    def __str__(self) -> str:
        return self.value


class Tarea:
    """
    Representa un **Nodo** dentro de la Lista Doblemente Enlazada.

    Cada instancia de `Tarea` cumple una doble función:
        1. Es el nodo de la estructura de datos: guarda referencias
           (`anterior` y `siguiente`) a los nodos vecinos.
        2. Es el contenedor de la información de negocio: id, título,
           descripción, prioridad y estado.

    Attributes:
        id_tarea (int): Identificador único de la tarea.
        titulo (str): Título breve de la tarea.
        descripcion (str): Descripción detallada de la tarea.
        prioridad (Prioridad): Nivel de prioridad (ALTA, MEDIA o BAJA).
        estado (Estado): Estado actual de la tarea (Pendiente/Completada).
        siguiente (Optional[Tarea]): Puntero al siguiente nodo de la lista.
        anterior (Optional[Tarea]): Puntero al nodo anterior de la lista.
    """

    def __init__(
        self,
        id_tarea: int,
        titulo: str,
        descripcion: str,
        prioridad: Prioridad,
        estado: Estado = Estado.PENDIENTE,
    ) -> None:
        """
        Inicializa un nuevo nodo de tipo `Tarea`.

        Args:
            id_tarea: Identificador único de la tarea.
            titulo: Título breve de la tarea.
            descripcion: Descripción detallada de la tarea.
            prioridad: Nivel de prioridad de la tarea.
            estado: Estado inicial de la tarea (por defecto `PENDIENTE`).
        """
        self.id_tarea: int = id_tarea
        self.titulo: str = titulo
        self.descripcion: str = descripcion
        self.prioridad: Prioridad = prioridad
        self.estado: Estado = estado

        # Punteros propios de la Lista Doblemente Enlazada.
        self.siguiente: Optional["Tarea"] = None
        self.anterior: Optional["Tarea"] = None

    def a_diccionario(self) -> Dict[str, Any]:
        """
        Convierte el nodo (sin sus punteros) a un diccionario plano.

        Los punteros `siguiente`/`anterior` NO se serializan: el orden de
        la lista se reconstruye únicamente recorriendo los nodos al
        momento de guardar, e insertando en el mismo orden al momento de
        cargar.

        Returns:
            Diccionario con los datos de la tarea, listo para `json.dump`.
        """
        return {
            "id_tarea": self.id_tarea,
            "titulo": self.titulo,
            "descripcion": self.descripcion,
            "prioridad": self.prioridad.name,
            "estado": self.estado.name,
        }

    def __repr__(self) -> str:
        """Representación técnica del nodo, útil para depuración (debug)."""
        return (
            f"Tarea(id={self.id_tarea}, titulo='{self.titulo}', "
            f"prioridad={self.prioridad.name}, estado={self.estado.name})"
        )


class ListaDobleTareas:
    """
    Implementación manual de una **Lista Doblemente Enlazada** para
    gestionar tareas.

    Esta clase NO utiliza `list` de Python como contenedor de los datos.
    En su lugar:
        - Mantiene únicamente dos punteros: `cabeza` (head) y `cola` (tail).
        - Cada nodo (`Tarea`) conoce a su `siguiente` y a su `anterior`.
        - Todo recorrido (buscar, eliminar, insertar ordenado, exportar)
          se realiza manualmente, nodo por nodo, siguiendo los punteros.

    Attributes:
        cabeza (Optional[Tarea]): Primer nodo de la lista (o None si está vacía).
        cola (Optional[Tarea]): Último nodo de la lista (o None si está vacía).
        tamanio (int): Cantidad de nodos actualmente en la lista.
        siguiente_id (int): Contador interno para autogenerar IDs únicos.
    """

    def __init__(self) -> None:
        """Inicializa una Lista Doblemente Enlazada vacía."""
        self.cabeza: Optional[Tarea] = None
        self.cola: Optional[Tarea] = None
        self.tamanio: int = 0
        self.siguiente_id: int = 1

    # ------------------------------------------------------------------
    # Métodos de inserción
    # ------------------------------------------------------------------

    def insertar_al_inicio(self, nodo: Tarea) -> None:
        """
        Inserta un nodo al inicio de la lista (antes de la cabeza actual).

        Args:
            nodo: Instancia de `Tarea` a insertar.
        """
        if self.cabeza is None:
            # Lista vacía: el nuevo nodo es cabeza y cola a la vez.
            self.cabeza = nodo
            self.cola = nodo
        else:
            nodo.siguiente = self.cabeza
            self.cabeza.anterior = nodo
            self.cabeza = nodo
        self.tamanio += 1

    def insertar_al_final(self, nodo: Tarea) -> None:
        """
        Inserta un nodo al final de la lista (después de la cola actual).

        Args:
            nodo: Instancia de `Tarea` a insertar.
        """
        if self.cola is None:
            # Lista vacía: el nuevo nodo es cabeza y cola a la vez.
            self.cabeza = nodo
            self.cola = nodo
        else:
            nodo.anterior = self.cola
            self.cola.siguiente = nodo
            self.cola = nodo
        self.tamanio += 1

    def insertar_ordenado_por_prioridad(self, nodo: Tarea) -> None:
        """
        Inserta un nodo en la posición correcta según su prioridad,
        manteniendo la lista siempre ordenada: ALTA -> MEDIA -> BAJA.

        Recorre manualmente la lista desde la cabeza hasta encontrar el
        primer nodo cuyo valor numérico de prioridad sea **mayor** al del
        nuevo nodo, e inserta justo antes de ese nodo. Si no encuentra
        ninguno (el nuevo nodo tiene la prioridad más baja de todas, o la
        lista está vacía), lo inserta al final.

        Args:
            nodo: Instancia de `Tarea` a insertar de forma ordenada.
        """
        # Caso especial: lista vacía.
        if self.cabeza is None:
            self.cabeza = nodo
            self.cola = nodo
            self.tamanio += 1
            return

        actual: Optional[Tarea] = self.cabeza
        while actual is not None:
            if nodo.prioridad.value < actual.prioridad.value:
                # El nuevo nodo debe insertarse ANTES de "actual".
                if actual.anterior is None:
                    # "actual" era la cabeza: el nuevo nodo pasa a serlo.
                    nodo.siguiente = actual
                    actual.anterior = nodo
                    self.cabeza = nodo
                else:
                    anterior_de_actual = actual.anterior
                    anterior_de_actual.siguiente = nodo
                    nodo.anterior = anterior_de_actual
                    nodo.siguiente = actual
                    actual.anterior = nodo
                self.tamanio += 1
                return
            actual = actual.siguiente

        # Se recorrió toda la lista sin insertar: va al final.
        self.insertar_al_final(nodo)

    # ------------------------------------------------------------------
    # Métodos de búsqueda y eliminación
    # ------------------------------------------------------------------

    def buscar_por_id(self, id_tarea: int) -> Optional[Tarea]:
        """
        Busca un nodo por su identificador único, recorriendo la lista
        manualmente desde la cabeza mediante el puntero `siguiente`.

        Args:
            id_tarea: Identificador de la tarea a buscar.

        Returns:
            El nodo `Tarea` si se encuentra, o `None` en caso contrario.
        """
        actual: Optional[Tarea] = self.cabeza
        while actual is not None:
            if actual.id_tarea == id_tarea:
                return actual
            actual = actual.siguiente
        return None

    def eliminar_por_id(self, id_tarea: int) -> bool:
        """
        Elimina el nodo cuyo id coincide con `id_tarea`, reconectando
        manualmente los punteros `siguiente`/`anterior` de sus vecinos.

        Args:
            id_tarea: Identificador de la tarea a eliminar.

        Returns:
            `True` si la tarea fue encontrada y eliminada, `False` si no
            existe ningún nodo con ese id.
        """
        nodo: Optional[Tarea] = self.buscar_por_id(id_tarea)
        if nodo is None:
            return False

        nodo_anterior = nodo.anterior
        nodo_siguiente = nodo.siguiente

        if nodo_anterior is not None:
            nodo_anterior.siguiente = nodo_siguiente
        else:
            # El nodo eliminado era la cabeza; el siguiente pasa a serlo.
            self.cabeza = nodo_siguiente

        if nodo_siguiente is not None:
            nodo_siguiente.anterior = nodo_anterior
        else:
            # El nodo eliminado era la cola; el anterior pasa a serlo.
            self.cola = nodo_anterior

        # Se limpian los punteros del nodo eliminado por buenas prácticas
        # (evita referencias colgantes y facilita el recolector de basura).
        nodo.siguiente = None
        nodo.anterior = None

        self.tamanio -= 1
        return True

    def marcar_como_completada(self, id_tarea: int) -> bool:
        """
        Cambia el estado de una tarea a `Estado.COMPLETADA`.

        Args:
            id_tarea: Identificador de la tarea a marcar como completada.

        Returns:
            `True` si la tarea fue encontrada y actualizada, `False` si
            no existe ningún nodo con ese id.
        """
        nodo = self.buscar_por_id(id_tarea)
        if nodo is None:
            return False
        nodo.estado = Estado.COMPLETADA
        return True

    def vaciar(self) -> None:
        """Elimina todos los nodos de la lista, dejándola vacía."""
        self.cabeza = None
        self.cola = None
        self.tamanio = 0

    # ------------------------------------------------------------------
    # Recorrido / iteración
    # ------------------------------------------------------------------

    def __iter__(self) -> Iterator[Tarea]:
        """
        Permite recorrer la lista con `for nodo in lista_de_tareas:`.

        Es un generador que recorre manualmente los nodos usando el
        puntero `siguiente`, sin apoyarse en ninguna lista nativa de
        Python para el almacenamiento.

        Yields:
            Cada nodo `Tarea`, en orden, desde la cabeza hasta la cola.
        """
        actual: Optional[Tarea] = self.cabeza
        while actual is not None:
            yield actual
            actual = actual.siguiente

    def __len__(self) -> int:
        """Permite usar `len(lista_de_tareas)` para obtener el tamaño."""
        return self.tamanio

    # ------------------------------------------------------------------
    # Exportación / Importación (para persistencia)
    # ------------------------------------------------------------------

    def a_lista_diccionarios(self) -> List[Dict[str, Any]]:
        """
        Exporta el contenido de la lista doble a una estructura de
        diccionarios, recorriendo manualmente todos los nodos.

        Nota didáctica: aquí se utiliza un `list` de Python únicamente
        como estructura **auxiliar y temporal** para poder serializar a
        JSON (el módulo estándar `json` solo sabe escribir listas y
        diccionarios nativos de Python). La `ListaDobleTareas` sigue
        siendo la única estructura de datos real que almacena las tareas
        durante la ejecución del programa; este `list` se genera "al
        vuelo" solo para la exportación y se descarta inmediatamente
        después de escribir el archivo.

        Returns:
            Lista de diccionarios, cada uno representando una tarea, en
            el mismo orden en que aparecen en la lista doblemente enlazada.
        """
        datos: List[Dict[str, Any]] = []
        actual: Optional[Tarea] = self.cabeza
        while actual is not None:
            datos.append(actual.a_diccionario())
            actual = actual.siguiente
        return datos

    def cargar_desde_lista_diccionarios(
        self, datos: List[Dict[str, Any]]
    ) -> None:
        """
        Reconstruye la Lista Doblemente Enlazada a partir de una lista de
        diccionarios (por ejemplo, leída desde un archivo JSON).

        Vacía la lista actual antes de cargar los nuevos datos, e inserta
        cada tarea al final (`insertar_al_final`) para respetar
        exactamente el orden original en el que fueron guardadas.

        Args:
            datos: Lista de diccionarios con la información de cada tarea.

        Raises:
            KeyError: Si algún diccionario no contiene las claves
                esperadas (`id_tarea`, `titulo`, `descripcion`,
                `prioridad`, `estado`).
            ValueError: Si el valor de `prioridad` o `estado` no coincide
                con ningún miembro válido del `Enum` correspondiente.
        """
        self.vaciar()
        max_id_encontrado = 0

        for registro in datos:
            nodo = Tarea(
                id_tarea=registro["id_tarea"],
                titulo=registro["titulo"],
                descripcion=registro["descripcion"],
                prioridad=Prioridad[registro["prioridad"]],
                estado=Estado[registro["estado"]],
            )
            self.insertar_al_final(nodo)
            max_id_encontrado = max(max_id_encontrado, nodo.id_tarea)

        # Se actualiza el contador de IDs para no generar duplicados
        # al crear nuevas tareas después de cargar el archivo.
        self.siguiente_id = max_id_encontrado + 1

    # ------------------------------------------------------------------
    # Persistencia en JSON
    # ------------------------------------------------------------------

    def guardar_en_json(self, ruta_archivo: str) -> None:
        """
        Guarda el estado actual de la lista doblemente enlazada en un
        archivo JSON, preservando el orden de los nodos.

        Args:
            ruta_archivo: Ruta (relativa o absoluta) del archivo `.json`
                donde se guardarán los datos.

        Raises:
            OSError: Si ocurre un problema de escritura en disco (por
                ejemplo, permisos insuficientes o ruta inválida).
        """
        datos = self.a_lista_diccionarios()

        directorio = os.path.dirname(ruta_archivo)
        if directorio and not os.path.exists(directorio):
            os.makedirs(directorio, exist_ok=True)

        try:
            with open(ruta_archivo, mode="w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, indent=4, ensure_ascii=False)
        except OSError as error:
            raise OSError(
                f"No se pudo guardar el archivo en '{ruta_archivo}': {error}"
            ) from error

    def cargar_desde_json(self, ruta_archivo: str) -> None:
        """
        Carga el contenido de un archivo JSON y reconstruye la lista
        doblemente enlazada a partir de él.

        Args:
            ruta_archivo: Ruta del archivo `.json` a cargar.

        Raises:
            FileNotFoundError: Si el archivo no existe todavía (por
                ejemplo, en el primer arranque de la aplicación). Se
                deja la lista vacía y se relanza la excepción para que
                el Controlador decida cómo informarlo al usuario.
            ValueError: Si el archivo existe pero su contenido no es un
                JSON válido o no tiene el formato esperado.
        """
        if not os.path.exists(ruta_archivo):
            # Manejo controlado: no es un error fatal del programa, solo
            # significa que todavía no hay datos previos guardados.
            self.vaciar()
            self.siguiente_id = 1
            raise FileNotFoundError(
                f"El archivo '{ruta_archivo}' no existe todavía. "
                "Se iniciará con una lista de tareas vacía."
            )

        try:
            with open(ruta_archivo, mode="r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"El archivo '{ruta_archivo}' no contiene un JSON válido: "
                f"{error}"
            ) from error

        self.cargar_desde_lista_diccionarios(datos)
