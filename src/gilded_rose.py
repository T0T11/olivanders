# -*- coding: utf-8 -*-
from datetime import date
from abc import ABC, abstractmethod

class ItemUpdater(ABC):
    """Estrategia base para actualizar items usando polimorfismo"""
    
    # Constantes para límites de calidad
    MIN_QUALITY = 0
    MAX_QUALITY = 50
    
    @abstractmethod
    def update_sell_in(self, item: 'Item', days: int) -> None:
        """Actualiza días restantes para vender
        
        Precondición: item no puede ser None, days > 0
        """
        pass
    
    @abstractmethod
    def update_quality(self, item: 'Item', days: int) -> None:
        """Actualiza la calidad del item
        
        Precondición: item no puede ser None, days > 0
        Postcondición: quality estará entre MIN_QUALITY y MAX_QUALITY
        """
        pass
    
    def update(self, item: 'Item', days: int) -> None:
        """Orquesta la actualización en el orden correcto
        
        Precondición: item debe ser válido, days debe ser positivo
        Postcondición: item tendrá todos sus atributos actualizados
        """
        if not item:
            raise ValueError("Item no puede ser None")
        if not isinstance(days, int) or days <= 0:
            raise ValueError(f"days debe ser un entero positivo, recibido: {days}")
        
        self.update_sell_in(item, days)
        self.update_quality(item, days)
        
        # Postcondición: asegurar invariantes
        assert isinstance(item.quality, int), "quality debe ser un entero"
        assert self.MIN_QUALITY <= item.quality <= self.MAX_QUALITY, \
            f"quality fuera de rango [{self.MIN_QUALITY}, {self.MAX_QUALITY}]: {item.quality}"


class NormalItemUpdater(ItemUpdater):
    """Actualiza items normales: -1 quality/día, -2 si vencido"""
    
    def update_sell_in(self, item: 'Item', days: int) -> None:
        if not isinstance(item.sell_in, int):
            raise TypeError(f"sell_in debe ser entero, recibido: {type(item.sell_in)}")
        item.sell_in -= days
    
    def update_quality(self, item: 'Item', days: int) -> None:
        if not isinstance(item.quality, int):
            raise TypeError(f"quality debe ser entero, recibido: {type(item.quality)}")
        
        decrease = 1 * days
        if item.sell_in < 0:
            decrease = 2 * days
        item.quality = max(self.MIN_QUALITY, item.quality - decrease)
        assert self.MIN_QUALITY <= item.quality <= self.MAX_QUALITY


class AgedBrieUpdater(ItemUpdater):
    """Aged Brie: aumenta +1 quality/día, +2 si vencido (max 50)"""
    
    def update_sell_in(self, item: 'Item', days: int) -> None:
        if not isinstance(item.sell_in, int):
            raise TypeError(f"sell_in debe ser entero, recibido: {type(item.sell_in)}")
        item.sell_in -= days
    
    def update_quality(self, item: 'Item', days: int) -> None:
        if not isinstance(item.quality, int):
            raise TypeError(f"quality debe ser entero, recibido: {type(item.quality)}")
        
        increase = 1 * days
        if item.sell_in < 0:
            increase = 2 * days
        item.quality = min(self.MAX_QUALITY, item.quality + increase)
        assert self.MIN_QUALITY <= item.quality <= self.MAX_QUALITY


class SulfurasUpdater(ItemUpdater):
    """Sulfuras (legendario): nunca cambia"""
    
    def update_sell_in(self, item: 'Item', days: int) -> None:
        pass  # Los items legendarios no vencen
    
    def update_quality(self, item: 'Item', days: int) -> None:
        pass  # Los items legendarios nunca pierden calidad


class BackstagePassUpdater(ItemUpdater):
    """Backstage passes: +1/día (>10d), +2/día (5-10d), +3/día (<5d), 0 si vencido"""
    
    def update_sell_in(self, item: 'Item', days: int) -> None:
        if not isinstance(item.sell_in, int):
            raise TypeError(f"sell_in debe ser entero, recibido: {type(item.sell_in)}")
        item.sell_in -= days
    
    def update_quality(self, item: 'Item', days: int) -> None:
        if not isinstance(item.quality, int):
            raise TypeError(f"quality debe ser entero, recibido: {type(item.quality)}")
        
        if item.sell_in < 0:
            item.quality = self.MIN_QUALITY
        elif item.sell_in < 5:
            item.quality = min(self.MAX_QUALITY, item.quality + 3 * days)
        elif item.sell_in < 10:
            item.quality = min(self.MAX_QUALITY, item.quality + 2 * days)
        else:
            item.quality = min(self.MAX_QUALITY, item.quality + 1 * days)
        
        assert self.MIN_QUALITY <= item.quality <= self.MAX_QUALITY


class ConjuredItemUpdater(ItemUpdater):
    """Conjured items: degradan 2x más rápido (-2/día, -4 si vencido)"""
    
    def update_sell_in(self, item: 'Item', days: int) -> None:
        if not isinstance(item.sell_in, int):
            raise TypeError(f"sell_in debe ser entero, recibido: {type(item.sell_in)}")
        item.sell_in -= days
    
    def update_quality(self, item: 'Item', days: int) -> None:
        if not isinstance(item.quality, int):
            raise TypeError(f"quality debe ser entero, recibido: {type(item.quality)}")
        
        decrease = 2 * days
        if item.sell_in < 0:
            decrease = 4 * days
        item.quality = max(self.MIN_QUALITY, item.quality - decrease)
        assert self.MIN_QUALITY <= item.quality <= self.MAX_QUALITY


class GildedRose:
    """Gestor de tienda de items con diferentes reglas de actualización.
    
    Invariante de clase: 
    - inventario nunca es None
    - ultima_fecha siempre es válida
    - Todos los items en inventario son válidos
    """

    def __init__(self, inventario):
        """Inicializa la tienda.
        
        Precondición: inventario debe ser una lista no vacía de Items válidos
        Postcondición: tienda está lista para actualizar items
        """
        if not inventario:
            raise ValueError("inventario no puede estar vacío")
        if not isinstance(inventario, list):
            raise TypeError(f"inventario debe ser una lista, recibido: {type(inventario)}")
        
        # Validar cada item
        for idx, item in enumerate(inventario):
            if not item:
                raise ValueError(f"Item en posición {idx} es None")
            if not isinstance(item, Item):
                raise TypeError(f"Item en posición {idx} no es de tipo Item: {type(item)}")
        
        self.inventario = inventario
        self.ultima_fecha = date.today()
        self.updaters = self._setup_updaters()
        
        # Postcondición: invariante de clase
        assert self.inventario is not None
        assert self.ultima_fecha is not None

    def _setup_updaters(self) -> dict:
        """Mapea tipos de items a sus estrategias de actualización
        
        Postcondición: retorna diccionario no vacío con todas las estrategias
        """
        updaters = {
            "Aged Brie": AgedBrieUpdater(),
            "Sulfuras, Hand of Ragnaros": SulfurasUpdater(),
            "Backstage passes to a TAFKAL80ETC concert": BackstagePassUpdater(),
            "Conjured Mana Cake": ConjuredItemUpdater(),
        }
        assert updaters, "updaters no puede estar vacío"
        return updaters
    
    def _get_updater(self, item: 'Item') -> ItemUpdater:
        """Obtiene la estrategia adecuada para actualizar un item
        
        Precondición: item no puede ser None
        Postcondición: siempre retorna un ItemUpdater válido (nunca None)
        """
        if not item:
            raise ValueError("item no puede ser None")
        if not hasattr(item, 'name'):
            raise AttributeError(f"item debe tener atributo 'name'")
        
        updater = self.updaters.get(item.name, NormalItemUpdater())
        assert updater is not None, "updater no debe ser None"
        return updater

    def update_date(self, nueva_fecha):
        """Hace avanzar el tiempo y actualiza todos los items.
        
        Precondición: nueva_fecha debe ser válida y posterior a ultima_fecha
        Postcondición: todos los items serán actualizados correctamente
        """
        if not nueva_fecha:
            raise ValueError("nueva_fecha no puede ser None")
        if not isinstance(nueva_fecha, date):
            raise TypeError(f"nueva_fecha debe ser date, recibido: {type(nueva_fecha)}")
        
        days = (nueva_fecha - self.ultima_fecha).days
        if days <= 0:
            raise ValueError(f"nueva_fecha debe ser posterior a {self.ultima_fecha}, recibido: {nueva_fecha}")
        
        self.ultima_fecha = nueva_fecha
        
        for idx, item in enumerate(self.inventario):
            try:
                updater = self._get_updater(item)
                updater.update(item, days)
            except (ValueError, TypeError, AssertionError) as e:
                raise RuntimeError(f"Error actualizando item {idx} ({item.name}): {str(e)}")
        
        # Postcondición: validar invariante
        assert self.ultima_fecha == nueva_fecha


class Item:
    """Representa un item en la tienda.
    
     Invariante de clase:
     - name no puede ser None ni vacío
     - sell_in debe ser un entero (puede ser negativo)
     - quality debe ser un entero entre 0 y 50 (inclusive)
     
     Se asume que los items son creados con valores válidos, por lo que no se validan en el constructor.

    Se mantiene simple como en la plantilla original del kata.
    """

    def __init__(self, name, sell_in, quality):
        
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return f"{self.name}, {self.sell_in}, {self.quality}"
    
