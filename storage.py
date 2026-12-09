"""SQLite persistence for the Lot 180 Hawker Hub- 126 Laksa.
Repository("hawker_hub.db")"""
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from decimal import Decimal

from models import (
    TableStatus, OrderStatus, PaymentStatus, HawkerError, TableError,
    StockError, PaymentError, MenuItem, DiningTable, Stall, HawkerHub,
    Customer, Order, OrderItem, CardPayment, QRPayment, EWalletPayment,
)


class Repository:
    def __init__(self, db_path="hawker_hub.db"):
        self.db_path = db_path
        self.create_tables()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def create_tables(self):
        with self.connect() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS hubs(
                hub_name TEXT PRIMARY KEY, location TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS stalls(
                stall_id TEXT PRIMARY KEY, stall_name TEXT NOT NULL,
                owner_name TEXT NOT NULL, is_open INTEGER NOT NULL DEFAULT 1);
            CREATE TABLE IF NOT EXISTS dining_tables(
                table_no INTEGER PRIMARY KEY, seats INTEGER NOT NULL CHECK(seats>0),
                status TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS menu_items(
                item_id TEXT PRIMARY KEY, stall_id TEXT NOT NULL,
                item_name TEXT NOT NULL, description TEXT DEFAULT '',
                price TEXT NOT NULL, category TEXT, available INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY(stall_id) REFERENCES stalls(stall_id)
                    ON UPDATE CASCADE ON DELETE CASCADE);
            CREATE TABLE IF NOT EXISTS customers(
                customer_id TEXT PRIMARY KEY, name TEXT NOT NULL,
                phone TEXT NOT NULL, email TEXT DEFAULT '');
            CREATE TABLE IF NOT EXISTS orders(
                order_id TEXT PRIMARY KEY, customer_id TEXT NOT NULL,
                table_no INTEGER, order_date TEXT NOT NULL, status TEXT NOT NULL,
                total_amount TEXT NOT NULL,
                FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
                FOREIGN KEY(table_no) REFERENCES dining_tables(table_no));
            CREATE TABLE IF NOT EXISTS order_items(
                line_id INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT NOT NULL,
                item_id TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>0),
                unit_price TEXT NOT NULL,
                FOREIGN KEY(order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
                FOREIGN KEY(item_id) REFERENCES menu_items(item_id));
            CREATE TABLE IF NOT EXISTS payments(
                payment_id TEXT PRIMARY KEY, order_id TEXT NOT NULL UNIQUE,
                amount TEXT NOT NULL, method TEXT NOT NULL, status TEXT NOT NULL,
                payment_time TEXT NOT NULL, reference TEXT,
                FOREIGN KEY(order_id) REFERENCES orders(order_id) ON DELETE CASCADE);
            """)

    # HUB
    def save_hub(self, hub):
        with self.connect() as c:
            c.execute("""INSERT INTO hubs VALUES(?,?)
                ON CONFLICT(hub_name) DO UPDATE SET location=excluded.location""",
                (hub.hub_name, hub.location))
        return hub

    def get_hub(self, hub_name):
        with self.connect() as c:
            r = c.execute("SELECT * FROM hubs WHERE hub_name=?", (hub_name,)).fetchone()
        if not r:
            return None
        hub = HawkerHub(r["hub_name"], r["location"])
        hub.stalls, hub.tables = self.list_stalls(), self.list_tables()
        return hub

    # STALLS
    def save_stall(self, stall):
        with self.connect() as c:
            c.execute("""INSERT INTO stalls VALUES(?,?,?,?)
                ON CONFLICT(stall_id) DO UPDATE SET stall_name=excluded.stall_name,
                owner_name=excluded.owner_name,is_open=excluded.is_open""",
                (str(stall.stall_id), stall.stall_name, stall.owner_name, int(stall.is_open)))
        return stall

    def get_stall(self, stall_id):
        with self.connect() as c:
            r = c.execute("SELECT * FROM stalls WHERE stall_id=?", (str(stall_id),)).fetchone()
        if not r:
            return None
        obj = Stall(r["stall_id"], r["stall_name"], r["owner_name"])
        obj.set_open(bool(r["is_open"]))
        obj.menu_items = self.list_menu_items(stall_id)
        return obj

    def list_stalls(self):
        with self.connect() as c:
            ids = c.execute("SELECT stall_id FROM stalls ORDER BY stall_id").fetchall()
        return [self.get_stall(r["stall_id"]) for r in ids]

    def delete_stall(self, stall_id):
        with self.connect() as c:
            cur = c.execute("DELETE FROM stalls WHERE stall_id=?", (str(stall_id),))
        return cur.rowcount > 0

    # DINING TABLES
    def save_table(self, table):
        with self.connect() as c:
            c.execute("""INSERT INTO dining_tables VALUES(?,?,?)
                ON CONFLICT(table_no) DO UPDATE SET seats=excluded.seats,status=excluded.status""",
                (table.table_no, table.seats, table.status.value))
        return table

    def get_table(self, table_no):
        with self.connect() as c:
            r = c.execute("SELECT * FROM dining_tables WHERE table_no=?", (table_no,)).fetchone()
        if not r:
            return None
        obj = DiningTable(r["table_no"], r["seats"])
        obj.status = TableStatus(r["status"])
        return obj

    def list_tables(self):
        with self.connect() as c:
            ids = c.execute("SELECT table_no FROM dining_tables ORDER BY table_no").fetchall()
        return [self.get_table(r["table_no"]) for r in ids]

    def delete_table(self, table_no):
        with self.connect() as c:
            cur = c.execute("DELETE FROM dining_tables WHERE table_no=?", (table_no,))
        return cur.rowcount > 0

    # MENU ITEMS
    def save_menu_item(self, item, stall_id):
        with self.connect() as c:
            c.execute("""INSERT INTO menu_items VALUES(?,?,?,?,?,?,?)
                ON CONFLICT(item_id) DO UPDATE SET stall_id=excluded.stall_id,
                item_name=excluded.item_name,description=excluded.description,
                price=excluded.price,category=excluded.category,available=excluded.available""",
                (str(item.item_id), str(stall_id), item.item_name, item.description,
                 str(item.price), item.category, int(item.available)))
        return item

    def get_menu_item(self, item_id):
        with self.connect() as c:
            r = c.execute("SELECT * FROM menu_items WHERE item_id=?", (str(item_id),)).fetchone()
        if not r:
            return None
        return MenuItem(r["item_id"], r["item_name"], r["description"],
                        Decimal(r["price"]), r["category"], bool(r["available"]))

    def list_menu_items(self, stall_id=None, available_only=False):
        sql, params, filters = "SELECT item_id FROM menu_items", [], []
        if stall_id is not None:
            filters.append("stall_id=?")
            params.append(str(stall_id))
        if available_only:
            filters.append("available=1")
        if filters:
            sql += " WHERE " + " AND ".join(filters)
        sql += " ORDER BY item_id"
        with self.connect() as c:
            rows = c.execute(sql, params).fetchall()
        return [self.get_menu_item(r["item_id"]) for r in rows]

    def update_menu_availability(self, item_id, available):
        with self.connect() as c:
            cur = c.execute("UPDATE menu_items SET available=? WHERE item_id=?",
                            (int(bool(available)), str(item_id)))
        return cur.rowcount > 0

    def delete_menu_item(self, item_id):
        with self.connect() as c:
            cur = c.execute("DELETE FROM menu_items WHERE item_id=?", (str(item_id),))
        return cur.rowcount > 0

    # CUSTOMERS
    def _customer_from_row(self, r):
        return Customer(r["customer_id"], r["name"], r["phone"], r["email"])

    def get_customer(self, customer_id):
        with self.connect() as c:
            r = c.execute("SELECT * FROM customers WHERE customer_id=?",
                          (str(customer_id),)).fetchone()
        if not r:
            return None
        customer = self._customer_from_row(r)
        customer._order_history = self.list_orders(customer_id=customer_id)
        return customer

    def save_customer(self, customer):
        with self.connect() as c:
            c.execute("""INSERT INTO customers VALUES(?,?,?,?)
                ON CONFLICT(customer_id) DO UPDATE SET name=excluded.name,
                phone=excluded.phone,email=excluded.email""",
                (str(customer.customer_id), customer.name, customer.phone, customer.email))
        return customer

    def list_customers(self):
        with self.connect() as c:
            ids = c.execute("SELECT customer_id FROM customers ORDER BY customer_id").fetchall()
        return [self.get_customer(r["customer_id"]) for r in ids]

    def delete_customer(self, customer_id):
        with self.connect() as c:
            cur = c.execute("DELETE FROM customers WHERE customer_id=?", (str(customer_id),))
        return cur.rowcount > 0

    # ORDERS
    def save_order(self, order):
        customer_id = str(order.customer.customer_id)
        table_no = order.table.table_no if order.table else None
        with self.connect() as c:
            c.execute("""INSERT INTO orders VALUES(?,?,?,?,?,?)
                ON CONFLICT(order_id) DO UPDATE SET customer_id=excluded.customer_id,
                table_no=excluded.table_no,order_date=excluded.order_date,
                status=excluded.status,total_amount=excluded.total_amount""",
                (str(order.order_id), customer_id, table_no, order.order_date.isoformat(),
                 order.status.value, str(order.total_amount)))
            c.execute("DELETE FROM order_items WHERE order_id=?", (str(order.order_id),))
            for line in order.get_items():
                c.execute("INSERT INTO order_items(order_id,item_id,quantity,unit_price) VALUES(?,?,?,?)",
                          (str(order.order_id), str(line.get_menu_item().item_id),
                           line.quantity, str(line.unit_price)))
        return order

    def get_order(self, order_id):
        with self.connect() as c:
            r = c.execute("SELECT * FROM orders WHERE order_id=?", (str(order_id),)).fetchone()
            lines = c.execute("""SELECT item_id,quantity,unit_price FROM order_items
                WHERE order_id=? ORDER BY line_id""", (str(order_id),)).fetchall()
        if not r:
            return None
        # Build the customer without loading its order history (avoids recursion).
        with self.connect() as c:
            cr = c.execute("SELECT * FROM customers WHERE customer_id=?",
                           (r["customer_id"],)).fetchone()
        if not cr:
            return None
        customer = self._customer_from_row(cr)
        table = self.get_table(r["table_no"]) if r["table_no"] is not None else None
        order = Order(customer, table, id=r["order_id"])
        order.order_date = datetime.fromisoformat(r["order_date"])
        order.status = OrderStatus(r["status"])
        for line in lines:
            item = self.get_menu_item(line["item_id"])
            if item is not None:
                oi = OrderItem(item, line["quantity"])
                oi.unit_price = Decimal(line["unit_price"])
                order._items.append(oi)
        order.total_amount = Decimal(r["total_amount"])
        return order

    def list_orders(self, customer_id=None, status=None):
        sql, params, filters = "SELECT order_id FROM orders", [], []
        if customer_id is not None:
            filters.append("customer_id=?")
            params.append(str(customer_id))
        if status is not None:
            filters.append("status=?")
            params.append(status.value if isinstance(status, OrderStatus) else str(status))
        if filters:
            sql += " WHERE " + " AND ".join(filters)
        sql += " ORDER BY order_date DESC"
        with self.connect() as c:
            ids = c.execute(sql, params).fetchall()
        return [self.get_order(r["order_id"]) for r in ids]

    def update_order_status(self, order_id, new_status):
        value = new_status.value if isinstance(new_status, OrderStatus) else str(new_status)
        OrderStatus(value)  # Validate enum value.
        with self.connect() as c:
            cur = c.execute("UPDATE orders SET status=? WHERE order_id=?",
                            (value, str(order_id)))
        return cur.rowcount > 0

    def delete_order(self, order_id):
        with self.connect() as c:
            cur = c.execute("DELETE FROM orders WHERE order_id=?", (str(order_id),))
        return cur.rowcount > 0

    # PAYMENTS
    def save_payment(self, payment, order_id):
        if isinstance(payment, CardPayment):
            method, ref = "CARD", payment.card_last4
        elif isinstance(payment, QRPayment):
            method, ref = "QR", payment.qr_reference
        elif isinstance(payment, EWalletPayment):
            method, ref = "EWALLET", payment.wallet_provider
        else:
            raise PaymentError("Unsupported payment type.")
        with self.connect() as c:
            c.execute("""INSERT INTO payments VALUES(?,?,?,?,?,?,?)
                ON CONFLICT(payment_id) DO UPDATE SET order_id=excluded.order_id,
                amount=excluded.amount,method=excluded.method,status=excluded.status,
                payment_time=excluded.payment_time,reference=excluded.reference""",
                (str(payment.payment_id), str(order_id), str(payment.amount), method,
                 payment.status.value, payment.payment_time.isoformat(), ref))
        return payment

    def get_payment(self, payment_id):
        with self.connect() as c:
            r = c.execute("SELECT * FROM payments WHERE payment_id=?",
                          (str(payment_id),)).fetchone()
        if not r:
            return None
        amount, ref = Decimal(r["amount"]), r["reference"]
        if r["method"] == "CARD":
            payment = CardPayment(r["payment_id"], amount, ref)
        else if r["method"] == "QR":
            payment = QRPayment(r["payment_id"], amount, ref)
        else if r["method"] == "EWALLET":
            payment = EWalletPayment(r["payment_id"], amount, ref)
        else:
            raise PaymentError("Unknown payment method in database.")
        payment.status = PaymentStatus(r["status"])
        payment.payment_time = datetime.fromisoformat(r["payment_time"])
        return payment

    def get_payment_for_order(self, order_id):
        with self.connect() as c:
            r = c.execute("SELECT payment_id FROM payments WHERE order_id=?",
                          (str(order_id),)).fetchone()
        return self.get_payment(r["payment_id"]) if r else None

    # REPORTING / RESET
    def table_counts(self):
        names = ("hubs", "stalls", "dining_tables", "menu_items",
                 "customers", "orders", "order_items", "payments")
        with self.connect() as c:
            return {name: c.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
                    for name in names}

    def clear_all(self):
        """Clear the database; intended only for resetting a demo/test database."""
        with self.connect() as c:
            for name in ("payments", "order_items", "orders", "menu_items",
                         "customers", "dining_tables", "stalls", "hubs"):
                c.execute(f"DELETE FROM {name}")
