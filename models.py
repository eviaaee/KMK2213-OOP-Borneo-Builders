"""Lot 180 Hawker Hub - 126 Laksa"""
from abc import ABC, abstractmethod
from decimal import Decimal, InvalidOperation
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
    def price(self):
        return self._price
        
    @price.setter
    def price(self,value):
        try:
            val = Decimal(str(value))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise HawkerError("Invalid menu price.") from exc
        if not val.is_finite() or val <= Decimal("0.00"):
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
    def seats(self):
        return self._seats

    @seats.setter
    def seats(self, value):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise TableError("DiningTable seats must be greater than 0")
        self._seats = value
    def is_available(self,party_size):
        if isinstance(party_size, bool) or not isinstance(party_size, int) or party_size <= 0:
            raise TableError("Party size must be a positive integer.")
        return self.status == TableStatus.AVAILABLE and self.seats >= party_size
    def assign_table(self,party_size):
        if not self.is_available(party_size):
            raise TableError(f"Table{self.table_no} is unavailable for {party_size} guests")
        self.status = TableStatus.OCCUPIED
    def release_table(self):
        self.status = TableStatus.AVAILABLE

# [R1]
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
        
# [R1]
class Customer:
    def __init__(self,customer_id,name,phone,email=""):
        self.customer_id = customer_id
        self.name = name
        self.phone = phone
        self.email = email
        self._order_history = []
    def update_info(self,name,phone,email):
        self.name = name
        self.phone = phone
        self.email = email
    def place_order(self,table=None):
        order = Order(customer=self, table=table)
        self._order_history.append(order)
        return order
    def get_order_history(self):
        return list(self._order_history)
    def __str__(self):
        return f"{self.customer_id} - {self.name} ({self.phone})"

# [R1]
class OrderItem:
    def __init__(self,item,quantity):
        if not isinstance(item, MenuItem):
            raise HawkerError("Invalid menu item.")
        if not item.is_available():
            raise StockError(f"{item.item_name} is currently out of stock.")

        self._menu_item = item
        self.unit_price = Decimal(str(item.price))
        self.set_quantity(quantity)

    # [R3]
    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self,value):
        self.set_quantity(value)

    @property
    def subtotal(self):
        return self.calculate_subtotal()

    def set_quantity(self,quantity):
        if (isinstance(quantity, bool) or not isinstance(quantity,int) or quantity <= 0):
            raise HawkerError("OrderItem quantity must be a positive integer greater than 0.")
        self._quantity = quantity
        
    def calculate_subtotal(self):
        return self.unit_price * Decimal(self._quantity)

    def get_menu_item(self):
        return self._menu_item

    def __str__(self):
        return (
            f"{self._quantity}x {self._menu_item.item_name} "
            f"@ RM{self.unit_price:.2f} = RM{self.subtotal:.2f}"
        )

# [R1]
class Order:
    order_counter = 100 

    _VALID_TRANSITIONS = {
        OrderStatus.DRAFT: {OrderStatus.CONFIRMED, OrderStatus.CANCELLED},
        OrderStatus.CONFIRMED: {OrderStatus.PREPARING, OrderStatus.CANCELLED},
        OrderStatus.PREPARING: {OrderStatus.READY, OrderStatus.CANCELLED},
        OrderStatus.READY: {OrderStatus.SERVED},
        OrderStatus.SERVED: set(), 
        OrderStatus.CANCELLED: set()
    }

    def __init__(self,customer,table=None,id=None):
        if id:
            self.order_id = id
        else:
            self.order_id = f"ORD-{Order.order_counter}"
            Order.order_counter += 1

        self.customer = customer
        self.table = table
        self.order_date = datetime.now()
        self.status = OrderStatus.DRAFT
        self._items = []
        self.total_amount = Decimal("0.00")

    def add_item(self,item,quantity):
        if self.status != OrderStatus.DRAFT:
            raise HawkerError(f"Cannot add items when order status is {self.status.value}.")

        if (isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0):
            raise HawkerError("Quantity must be a positive integer.")

        if not isinstance(item, MenuItem):
            raise HawkerError("Invalid menu item.")

        if not item.is_available():
            raise StockError(f"{item.item_name} is currently out of stock.")

        for existing in self._items:
            if existing.get_menu_item().item_id == item.item_id:
                existing.set_quantity(existing.quantity + quantity)
                self.calculate_total()
                return

        new_order_item = OrderItem(item, quantity)
        self._items.append(new_order_item)
        self.calculate_total()

    def remove_item(self,item):
        if self.status != OrderStatus.DRAFT:
            raise HawkerError(f"Cannot remove items when order status is {self.status.value}.")

        if item not in self._items:
            raise HawkerError("OrderItem not found in this order.")

        self._items.remove(item)
        self.calculate_total()

    def update_quantity(self,item,quantity):
        if self.status != OrderStatus.DRAFT:
            raise HawkerError(f"Cannot update quantities when order status is {self.status.value}.")

        if item not in self._items:
            raise HawkerError("OrderItem not found in this order.")

        item.set_quantity(quantity)
        self.calculate_total()

    def calculate_total(self):
        self.total_amount = sum((item.calculate_subtotal() for item in self._items), Decimal("0.00"))
        return self.total_amount

    def confirm(self):
        if not self._items:
            raise HawkerError("Cannot confirm an empty order.")
        self.update_status(OrderStatus.CONFIRMED)

    def update_status(self,status):
        if not isinstance(status, OrderStatus):
            raise HawkerError("Invalid OrderStatus provided.")

        allowed_next = self._VALID_TRANSITIONS.get(self.status, set())
        if status not in allowed_next:
            raise HawkerError(f"Invalid state transition: cannot move from {self.status.value} to {status.value}.")
        self.status = status

    def cancel(self):
        self.update_status(OrderStatus.CANCELLED)

    def get_items(self):
        return list(self._items)

    def __len__(self):
        return sum(item.quantity for item in self._items)

    def __str__(self):
        table_info = f"Table {self.table.table_no}"if self.table else "Takeaway"
        return (
            f"Order {self.order_id} | Customer: {self.customer.name} " 
            f"({table_info}) | Status: {self.status.value} | " 
            f"Total: RM{self.total_amount:.2f}"
        )

# [R4]
class Payment(ABC):
    currency = "RM"

    def __init__(self,payment_id,amount):
        self.payment_id = payment_id
        try:
            self.amount = Decimal(str(amount))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise PaymentError("Invalid payment amount.") from exc

        if not self.amount.is_finite() or self.amount <= Decimal("0.00"):
            raise PaymentError("Payment amount must be greater than RM0.00")

        self.status = PaymentStatus.PENDING
        self.payment_time = datetime.now()

    @abstractmethod
    def process_payment(self):
        pass

    @abstractmethod
    def get_payment_method(self):
        pass

class DigitalPayment(Payment, ABC):
    def __init__(self, payment_id, amount, transaction_ref):
        super().__init__(payment_id, amount)

        if not isinstance(transaction_ref, str) or not transaction_ref.strip():
            raise PaymentError(
                "Transaction reference cannot be empty."
            )

        self.transaction_ref = transaction_ref

# [R5]
class CardPayment(Payment):
    def __init__(self,payment_id,amount,card_last4):
        super().__init__(payment_id,amount)

        if not str(card_last4).isdigit() or len(str(card_last4)) != 4:
            raise PaymentError("Enter the last 4 digits of the card.")

        self.card_last4 = str(card_last4)

    def process_payment(self):
        self.status = PaymentStatus.COMPLETED
        return True

    def get_payment_method(self):
        return "Card Payment"

    def generate_receipt(self):
        return f"Receipt {self.payment_id} | Card (****{self.card_last4}) | RM{self.amount:.2f} | {self.status.value}"

# [R5]
class QRPayment(DigitalPayment):
    def __init__(self, payment_id, amount, qr_reference):
        super().__init__(
            payment_id, amount, qr_reference
        )
        self.qr_reference = qr_reference

    def process_payment(self):
        self.status = PaymentStatus.COMPLETED
        return True

    def get_payment_method(self):
        return "QR Payment"

    def generate_receipt(self):
        return f"Receipt {self.payment_id} | QR ({self.qr_reference}) | RM{self.amount:.2f} | {self.status.value}"

# [R5] [R6]
class EWalletPayment(DigitalPayment):
    def __init__(self,payment_id,amount,wallet_provider):
        super().__init__(payment_id,amount,wallet_provider)
        self.wallet_provider = wallet_provider

    def process_payment(self):
        self.status = PaymentStatus.COMPLETED
        return True

    def get_payment_method(self):
        return "E-Wallet Payment"

    def generate_receipt(self):
        return f"Receipt {self.payment_id} | E-Wallet ({self.wallet_provider}) | RM{self.amount:.2f} | {self.status.value}" 
