"""Lot 180 Hawker Hub - 126 Laksa"""
from abc import ABC, abstractmethod
from decimal import Decimal
from datetime import datetime
from enum import Enum

class TableStatus(Enum):
    AVAILABLE = "AVAILABLE"
    OCCUPIED = "OCCUPIED"

class OrderStatus(Enum):
    DRAFT = "DRAFT"
    CONFIRMED = "CONFIRMED"
    PREPARING = "PREPARING"
    READY = "READY"
    SERVED = "SERVED"
    CANCELLED = "CANCELLED"

class PaymentStatus(Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

# [R8]
class HawkerError(Exception): pass
class TableError(HawkerError): pass
class StockError(HawkerError): pass
class PaymentError(HawkerError): pass

# [R1]
class MenuItem: 
    currency= "RM"
    def __init__(self,item_id,item_name,description,price,category,available=True):
        self.item_id = item_id
        self.item_name = item_name
        self.description = description
        self.price = price
        self.category = category
        self.available = available

    # [R3]
    @property
    def price(self):return self._price
        
    @price.setter
    def price(self, value):
        val = Decimal(str(value))
        if val <= Decimal("0.00"):
            raise HawkerError("MenuItem price must be greater than RM0.00")
        self._price = val

    def update_details(self,name,description):
        self.item_name = name
        self.description = description
    def update_price(self, price):
        self.price = price
    def set_availability(self, available):
        self.available = bool(available)
    def is_available(self):
        return self.available

    # [R7]
    @classmethod 
    def from_dict(cls, data):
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
    def format_price(amount):
        return f"RM {Decimal(str(amount)):.2f}"

# [R1]
class DiningTable:
    def __init__(self,table_no,seats):
        self.table_no = table_no
        self.seats = seats
        self.status = TableStatus.AVAILABLE

    @property
    def seats(self):return self._seats

    @seats.setter
    def seats(self, value):
        if not isinstance(value, int) or value <=0:
            raise TableError("DiningTable seats must be greater than 0")
        self._seats = value
    def is_available(self,party_size):
        return self.status == TableStatus.AVAILABLE and self.seats >= party_size
    def assign_table(self,party_size):
        if not self.is_available(party_size):
            raise TableError(f"Table{self.table_no} is unavailable for {party_size} guests")
        self.status = TableStatus.OCCUPIED
    def release_table(self):
        self.status = TableStatus.AVAILABLE

# [R1}
class Stall:
    def __init__(self,stall_id,stall_name,owner_name):
        self.stall_id = stall_id
        self.stall_name = stall_name
        self.owner_name = owner_name
        self.is_open = True
        self.menu_items = []

    def add_menu_item(self,item):
        self.menu_items.append(item)
    def remove_menu_item(self,item):
        if item in self.menu_items:
            self.menu_items.remove(item)
    def show_menu(self):
        return [item for item in self.menu_items if item.is_available()]
    def set_open(self,is_open):
        self.is_open = bool(is_open)

# [R1]
class HawkerHub:
    def __init__(self,hub_name,location):
        self.hub_name = hub_name
        self.location = location
        self.stalls = []
        self.tables = []

    def add_stall(self,stall):
        self.stalls.append(stall)
    def remove_stall(self,stall):
        if stall in self.stalls:
            self.stalls.remove(stall)
    def list_stalls(self):
        return list(self.stalls)
    def add_table(self,table):
        self.tables.append(table)
    def find_available_table(self,party_size):
        for table in self.tables:
            if table.is_available(party_size):
                return table
        return None

# [R4]
class Payment(ABC):

    currency = "RM"

    def __init__(self, payment_id, amount):
        self.payment_id = payment_id
        self.amount = Decimal(str(amount))

        if self.amount <= Decimal("0.00"):
            raise PaymentError("Payment amount must be greater than RM0.00")

        self.status = PaymentStatus.PENDING
        self.payment_time = datetime.now()

    @abstractmethod
    def process_payment(self):
        pass

    @abstractmethod
    def get_payment_method(self):
        pass


# [R5]
class CardPayment(Payment):

    def __init__(self, payment_id, amount, card_last4):
        super().__init__(payment_id, amount)

        if not str(card_last4).isdigit() or len(str(card_last4)) != 4:
            raise PaymentError("Enter the last 4 digits of the card.")

        self.card_last4 = str(card_last4)

    def process_payment(self):
        self.status = PaymentStatus.COMPLETED
        return True

    def get_payment_method(self):
        return "Card Payment"


class QRPayment(Payment):

    def __init__(self, payment_id, amount, qr_reference):
        super().__init__(payment_id, amount)

        if not qr_reference:
            raise PaymentError("QR reference cannot be empty.")

        self.qr_reference = qr_reference

    def process_payment(self):
        self.status = PaymentStatus.COMPLETED
        return True

    def get_payment_method(self):
        return "QR Payment"


class EWalletPayment(Payment):

    def __init__(self, payment_id, amount, wallet_provider):
        super().__init__(payment_id, amount)

        if not wallet_provider:
            raise PaymentError("Wallet provider cannot be empty.")

        self.wallet_provider = wallet_provider

    def process_payment(self):
        self.status = PaymentStatus.COMPLETED
        return True

    def get_payment_method(self):
        return "E-Wallet Payment"


