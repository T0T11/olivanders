# -*- coding: utf-8 -*-
from datetime import date

class GildedRose:

    def __init__(self, inventario):
        self.inventario = inventario
        self.ultima_fecha = date.today()

    def update_date(self, nueva_fecha):
      days = (nueva_fecha - self.ultima_fecha).days
      if days <= 0: 
          return
        for item in self.inventario:
        estrategia = strategy_for(item)


class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)
