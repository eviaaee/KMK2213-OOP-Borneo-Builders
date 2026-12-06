"""Lot 180 Hawker Hub - 126 Laksa"""
from abc import ABC, abstractmethod
from decimal import Decimal
from datetime import datetime

# [R8]
class HawkerError(Exception): pass
class TableError(HawkerError): pass
class StockError(HawkerError): pass
class PaymentError(HawkerError): pass

# [R1]
class MenuItem: 
    currency="RM"
    def __init__(self,item_id: str,item_name: str,description: str,price: Decimal, category: str,available: bool = True):
        self.item_id = item_id
        self.item_name = item_name
        self.description = description
        self.price = price
        self.category = category
        self.available = available

    # [R3]
    @property
    def price(self) -> Decimal:return self._price
        
    @price.setter
    def price(self, value: Decimal) -> None:
        val = Decimal(str(value))
        if val <= Decimal("0.00"):
            raise HawkerError("MenuItem price must be greater than RM0.00")
        self._price = val

    def update_details(self, name: str,description: str) -> None:
        self.item_name = name
        self.description = description
    def update_price(self, price: Decimal) -> None:
        self.price = price
    def set_availability(self, available: bool) -> None:
        self.available = bool(available)
    def is_available(self) -> bool:
        return self.available

    # [R7]
    @classmethod 
    def from_dict(cls, data: dict) -> "MenuItem":
        return cls(
            item_id=data["item_id"],
            item_name=data["item_name"],
            description=data.get("description", ""),
            price=Decimal(str(data["price"])),
            category=data.get("category"),
            available=data.get("available", True),
        )

    # [R7]
    @staticmethod
    def format_price(amount: Decimal) -> str:
        return f"RM {Decimal(str(amount)):.2f}"

# [R1]
class DiningTable:
    def __init__(self,table_no: int,seats: int):
        self.table_no = table_no
        self.seats = seats
        self.status = "AVAILABLE"

    @property
    def seats(self) -> int:return self._seats

    @seats.setter
    def seats(self, value: int) -> None:
        if not isinstance(value, int) or value <=0:
            raise TableError("DiningTable seats must be greater than 0")
        self._seats = value
    def is_available(self, party_size: int) -> bool:
        return self.status == "AVAILABLE" and self.seats >= party_size
    def assign_table(self, party_size: int) -> None:
        if not self.is_available(party_size):
            raise TableError(f"Table{self.table_no} is unavailable for {party_size} guests")
        self.status = "OCCUPIED"
    def release_table(self) -> None:
        self.status = "AVAILABLE"

# [R1}
class HawkerStall:
    def __init__(self,stall_id: str,stall_name: str,owner_name: str):
        self.stall_id = stall_id
        self.stall_name = stall_name
        self.owner_name = owner_name
        self.is_open = True
        self.menu_items: list[MenuItem] = []

    def add_menu_item(self,item: MenuItem) -> None:
        self.menu_items.append(item)
    def remove_menu_item(self,item: MenuItem) -> None:
        if item in self.menu_items:
            self.menu_items.remove(item)
    def show_menu(self) -> list[MenuItem]:
        return [item for item in self.menu_items if item.is_available()]
    def set_open(self,is_open: bool) -> None:
        self.is_open = bool(is_open)

# [R1]
class HawkerClub:
    def __init__(self,club_name: str,location: str):
        self.club_name = club_name
        self.location = location
        self.stalls: list[HawkerStall] = []
        self.tables: list[DiningTable] = []

    def add_stall(self,stall: HawkerStall) -> None:
        self.stalls.append(stall)
    def remove_stall(self,stall: HawkerStall) -> None:
        if stall in self.stalls:
            self.stalls.remove(stall)
    def list_stalls(self) -> list[HawkerStall]:
        return list(self.stalls)
    def add_table(self,table: DiningTable) -> None:
        self.tables.append(table)
    def find_available_table(self,party_size: int) -> DiningTable | None:
        for table in self.tables:
            if table.is_available(party_size):
                return table
        return None