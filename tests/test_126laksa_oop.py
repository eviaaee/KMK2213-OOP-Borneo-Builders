"""
126 Laksa - Lot 180 Hawker Hub
KMK2213 Object-Oriented Programming
Group: Borneo Builders
Prepared by: Member 5

Automated tests for core OOP functionality.
"""

import unittest
import pathlib
import sys
from decimal import Decimal

sys.path.insert(
    0, str(pathlib.Path(__file__).resolve().parents[1])
)

from models import (
    MenuItem,
    DiningTable,
    TableStatus,
    Payment,
    CardPayment,
    QRPayment,
    EWalletPayment,
    PaymentStatus,
    HawkerError,
    TableError,
    PaymentError
)


class Test126LaksaOOP(unittest.TestCase):

    def setUp(self):
        self.item = MenuItem(
            1,
            "Sarawak Laksa",
            "Traditional Sarawak Laksa",
            8.00,
            "Food"
        )

        self.table = DiningTable(1, 4)

    # R1 - Classes and Objects
    def test_r1_object_creation(self):
        self.assertIsInstance(self.item, MenuItem)
        self.assertIsInstance(self.table, DiningTable)

    # R2 - Constructors and Object State
    def test_r2_constructor(self):
        self.assertEqual(self.item.item_name, "Sarawak Laksa")
        self.assertEqual(self.table.table_no, 1)
        self.assertEqual(self.table.seats, 4)
        self.assertEqual(
            self.table.status, TableStatus.AVAILABLE
        )

    def test_r2_table_assignment(self):
        self.table.assign_table(2)
        self.assertEqual(
            self.table.status, TableStatus.OCCUPIED
        )

        self.table.release_table()
        self.assertEqual(
            self.table.status, TableStatus.AVAILABLE
        )

    # R3 - Encapsulation
    def test_r3_price_update(self):
        self.item.update_price(9.50)
        self.assertEqual(
            self.item.price, Decimal("9.50")
        )

    def test_r3_invalid_price(self):
        with self.assertRaises(HawkerError):
            self.item.price = -5

    # R4 - Abstraction
    def test_r4_abstract_payment(self):
        with self.assertRaises(TypeError):
            Payment("P001", 10.00)

    # R5 - Inheritance
    def test_r5_payment_inheritance(self):
        self.assertTrue(issubclass(CardPayment, Payment))
        self.assertTrue(issubclass(QRPayment, Payment))
        self.assertTrue(issubclass(EWalletPayment, Payment))

    # R6 - Polymorphism
    def test_r6_payment_polymorphism(self):
        payments = [
            CardPayment("P001", 10.00, "1234"),
            QRPayment("P002", 10.00, "QR001"),
            EWalletPayment("P003", 10.00, "Demo Wallet")
        ]

        expected_methods = [
            "Card Payment",
            "QR Payment",
            "E-Wallet Payment"
        ]

        for payment, method in zip(
            payments, expected_methods
        ):
            with self.subTest(method=method):
                self.assertEqual(
                    payment.get_payment_method(), method
                )
                self.assertTrue(payment.process_payment())
                self.assertEqual(
                    payment.status,
                    PaymentStatus.COMPLETED
                )

    # R7 - Static and Class Methods
    def test_r7_static_method(self):
        self.assertEqual(
            MenuItem.format_price(8.00),
            "RM 8.00"
        )

    def test_r7_class_method(self):
        item = MenuItem.from_dict({
            "item_id": 2,
            "item_name": "Special Laksa",
            "description": "Demonstration item",
            "price": "12.00",
            "category": "Food"
        })

        self.assertIsInstance(item, MenuItem)
        self.assertEqual(item.price, Decimal("12.00"))

    # R8 - Exception Handling
    def test_r8_invalid_table_capacity(self):
        with self.assertRaises(TableError):
            DiningTable(2, -4)

    def test_r8_exceed_table_capacity(self):
        with self.assertRaises(TableError):
            self.table.assign_table(6)

    def test_r8_invalid_payment_amount(self):
        with self.assertRaises(PaymentError):
            CardPayment("P004", -10, "1234")

    def test_r8_invalid_card_details(self):
        with self.assertRaises(PaymentError):
            CardPayment("P005", 10.00, "12")


if __name__ == "__main__":
    unittest.main(verbosity=2)
