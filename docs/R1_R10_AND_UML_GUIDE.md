
# 126 Laksa – Lot 180 Hawker Hub

## R1–R10 OOP Source Map and UML Guide

**Course:** KMK2213 Object-Oriented Programming  
**Group:** Borneo Builders  
**Prepared by:** Member 5  
**Status:** Development and integration in progress

## 1. Project Overview

The 126 Laksa Ordering and Management System is an
educational application developed for Lot 180 Hawker Hub.

The system applies Object-Oriented Programming (OOP)
concepts to represent menu items, hawker stalls, dining
tables, customers, orders and payment transactions.

The browser-based interface allows customers to browse
the menu, select food items, place orders and track their
order status. The system is designed to support staff
operations and simulated payment transactions.

All payments are for educational demonstration purposes.
No real financial transactions are performed.

## 2. R1–R10 OOP Requirements

| Requirement | Source Code Evidence | Explanation |
|---|---|---|
| R1 Classes and Objects | `MenuItem`, `DiningTable`, `Stall`, `HawkerHub`, `Customer`, `OrderItem`, `Order` | Classes represent real-world entities in the hawker hub system. Objects are created from these classes to represent individual menu items, tables, customers and orders. |
| R2 Constructors and State | `MenuItem.__init__()`, `DiningTable.__init__()`, `Customer.__init__()`, `Order.__init__()` | Constructors initialise object attributes. Object state changes when prices are updated, tables are assigned or orders are processed. |
| R3 Encapsulation | `MenuItem._price`, `DiningTable._seats`, `OrderItem._quantity`, `Order._items` | Internal attributes are managed through properties and methods to prevent invalid values and uncontrolled modifications. |
| R4 Abstraction | `Payment(ABC)`, `process_payment()`, `get_payment_method()` | The abstract Payment class defines a common interface for different payment methods. |
| R5 Inheritance | `CardPayment`, `QRPayment`, `EWalletPayment`, `HawkerError`, `TableError`, `StockError`, `PaymentError` | Payment subclasses inherit from Payment, while specialised exceptions inherit from HawkerError. |
| R6 Polymorphism | `process_payment()`, `get_payment_method()` | Different payment objects implement the same methods according to their respective payment types. |
| R7 Static and Class Methods | `MenuItem.format_price()`, `MenuItem.from_dict()` | The static method formats monetary values, while the class method creates MenuItem objects from dictionaries. |
| R8 Exception Handling | `HawkerError`, `TableError`, `StockError`, `PaymentError` | Custom exceptions are used to represent invalid prices, table errors, stock errors and payment errors. Controller compatibility remains pending. |
| R9 Graphical User Interface | `static/index.html`, `static/style.css`, `static/app.js` | The browser interface provides navigation, menu browsing, shopping basket, checkout and other customer and staff features. Functional testing is pending. |
| R10 Code Organisation | `main.py`, `models.py`, `storage.py`, `catalog.json`, `static/`, `docs/`, `tests/` | The application separates its models, controller, database, interface, documentation and tests into different files and folders. |

## 3. Detailed OOP Explanation

### R1 – Classes and Objects

Classes act as templates for creating objects.

For example, MenuItem represents a food or beverage
offered by a stall. DiningTable represents a physical
table, while Customer represents a person placing an order.

Example:

```python
item = MenuItem(
    1,
    "Sarawak Laksa",
    "Traditional Sarawak Laksa",
    8.00,
    "Food"
)

table = DiningTable(1, 4)
```

These objects contain their own attributes and behaviour.

The example price is a demonstration value rather than
a verified restaurant menu price.

### R2 – Constructors and Object State

Constructors initialise the attributes of newly created
objects through the `__init__()` method.

For example, a DiningTable object stores its table number,
number of seats and current availability status.

```python
table = DiningTable(1, 4)

table.assign_table(2)

table.release_table()
```

The table initially has an AVAILABLE status. Assigning
the table changes its status to OCCUPIED, while releasing
the table returns it to AVAILABLE.

### R3 – Encapsulation

Encapsulation protects the internal data of an object
and controls how its attributes are modified.

The MenuItem class uses a property setter to prevent
invalid menu prices.

```python
item.update_price(9.00)
```

An attempt to assign a negative price should raise an
exception.

```python
item.price = -5
```

The DiningTable and OrderItem classes also use controlled
attributes to validate seat capacity and order quantity.

Python's single underscore is a non-public naming
convention rather than a strict access restriction.

### R4 – Abstraction

The Payment class uses Python's Abstract Base Class
(ABC) mechanism.

It defines a common interface for payment operations
through abstract methods.

```python
process_payment()
get_payment_method()
```

Concrete payment subclasses provide their own
implementations of these methods.

This allows the application to work with a common
payment interface without depending on every internal
implementation detail.

### R5 – Inheritance

Inheritance allows subclasses to reuse and extend
the attributes and behaviour of a superclass.

The current payment model contains the following
inheritance relationships:

- CardPayment inherits from Payment.
- QRPayment inherits from Payment.
- EWalletPayment inherits from Payment.

The exception hierarchy also demonstrates inheritance:

- TableError inherits from HawkerError.
- StockError inherits from HawkerError.
- PaymentError inherits from HawkerError.

The final inheritance structure must be checked against
the approved UML diagram after Member 3 completes the
payment implementation.

### R6 – Polymorphism

Polymorphism allows different objects to respond to
the same method call in their own way.

The payment subclasses share the methods
`process_payment()` and `get_payment_method()`.

```python
for payment in payments:
    print(payment.get_payment_method())
    payment.process_payment()
```

Here, payments represents a collection of concrete
payment objects created using their respective constructors.

Each object provides behaviour according to its
specific payment type.

Integration of these classes into the website checkout
must be verified during final testing.

### R7 – Static and Class Methods

The MenuItem class contains both static and class methods.

The static method formats monetary values without
requiring an existing MenuItem object.

```python
print(MenuItem.format_price(8.00))
```

Expected output:

```text
RM 8.00
```

The class method creates a MenuItem object from
dictionary data.

```python
item = MenuItem.from_dict({
    "item_id": 2,
    "item_name": "Special Laksa",
    "description": "Demonstration item",
    "price": "12.00",
    "category": "Food"
})
```

These methods improve code reusability and provide
alternative ways to create and manage objects.

### R8 – Exception Handling

Exception handling allows the application to respond
to invalid operations in a controlled manner.

```python
try:
    table = DiningTable(2, -4)
except TableError as error:
    print(error)
```

The expected behaviour is that the invalid seat capacity
is rejected and an error message is displayed.

The final controller must also handle exceptions from
the customer, order, payment and storage components.

Exception names and imports must be consistent across
all Python files.

### R9 – Graphical User Interface

The system uses a browser-based graphical user interface.

The interface is separated into three files:

- index.html: Website structure and navigation.
- style.css: Website appearance and responsive layout.
- app.js: User interactions and API communication.

The interface has been rebranded from the original
SANTAPAN SARAWAK prototype to 126 Laksa.

The intended features include:

- Homepage and restaurant information.
- Menu browsing and searching.
- Shopping basket and checkout.
- Simulated payment selection.
- Order tracking.
- Customer rewards.
- Staff management.
- Feedback and help.

The functionality of these features must be confirmed
through browser testing after backend integration.

### R10 – Code Organisation

The application separates its responsibilities into
different modules.

This improves readability, maintainability and teamwork.

The controller handles communication between the
website and the backend, while the model classes
represent the system's objects and business rules.

The storage module manages persistent application data.

## 4. UML Class Diagram

The following diagram represents relationships found
in the reviewed model source code.

It is a development-stage diagram and must be compared
with the group's final approved UML diagram.

```mermaid
classDiagram
    HawkerHub o-- Stall : manages
    HawkerHub o-- DiningTable : manages
    Stall o-- MenuItem : contains
    Customer -- Order : places
    Order --> DiningTable : assigned table
    Order *-- OrderItem : contains
    OrderItem --> MenuItem : references

    Payment <|-- CardPayment
    Payment <|-- QRPayment
    Payment <|-- EWalletPayment

    Exception <|-- HawkerError
    HawkerError <|-- TableError
    HawkerError <|-- StockError
    HawkerError <|-- PaymentError

    Handler ..> Repository : invokes
```

### UML Relationships

| Relationship | Example | Explanation |
|---|---|---|
| Association | Customer and Order | An order references its customer. |
| Aggregation | HawkerHub and Stall | The hub maintains a collection of stalls. |
| Aggregation | Stall and MenuItem | A stall maintains a collection of menu items. |
| Composition | Order and OrderItem | Order items are created and maintained within an order. |
| Inheritance | Payment and CardPayment | CardPayment extends the Payment superclass. |
| Dependency | Handler and Repository | The application controller invokes repository operations. |

### UML Visibility

- `+` represents public attributes and methods.
- `-` represents non-public or internal attributes.
- A hollow triangle represents inheritance.
- A hollow diamond represents aggregation.
- A filled diamond represents composition.
- A dashed arrow represents dependency.

The final diagram should reflect the actual implementation
rather than introducing classes that do not exist in
the completed source code.

## 5. System Architecture

```mermaid
flowchart TD
    A[Customer and Staff]
    B[Browser GUI]
    C[main.py Controller]
    D[models.py OOP Classes]
    E[storage.py Repository]
    F[(SQLite Database)]
    G[catalog.json]

    A --> B
    B <--> C
    C --> D
    C <--> E
    E <--> F
    E --> G
```

This diagram represents the intended application
architecture. Full integration between the repository
and the updated OOP classes remains to be verified.

## 6. Project File Structure

```text
KMK2213-OOP-Borneo-Builders/
|
|-- main.py
|-- models.py
|-- storage.py
|-- mainfile.ipynb
|-- catalog.json
|-- PHOTO_MANIFEST.json
|-- requirements.txt
|-- README.md
|
|-- static/
|   |-- index.html
|   |-- style.css
|   |-- app.js
|   |-- photos/
|
|-- docs/
|   |-- R1_R10_AND_UML_GUIDE.md
|   |-- PHOTO_REPLACEMENT_GUIDE.md
|
|-- tests/
```

### File Responsibilities

| File | Responsibility |
|---|---|
| main.py | Application controller, HTTP server, API routes and OOP Tour |
| models.py | OOP classes and business rules |
| storage.py | Database operations and persistent storage |
| mainfile.ipynb | Notebook-based application launcher |
| catalog.json | Restaurant menu data |
| PHOTO_MANIFEST.json | Photograph information and credits |
| index.html | Website structure |
| style.css | Website design |
| app.js | Website functionality |
| README.md | Installation and usage instructions |
| tests/ | Application and model testing |
| docs/ | Project documentation |

## 7. Running the Application

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
python main.py
```

The intended local website address is:

```text
http://127.0.0.1:8795/
```

To execute the preliminary OOP Tour:

```bash
python main.py --tour
```

The OOP Tour is designed to demonstrate the R1–R10
requirements using the project's model classes.

These commands require compatible model classes,
repository methods and exception imports.

## 8. Suggested University Demonstration

1. Launch the application using main.py or the notebook.
2. Display the 126 Laksa homepage.
3. Browse the available food and beverage menu.
4. Add menu items to the shopping basket.
5. Review the selected quantities and total price.
6. Select self-collection or table delivery.
7. Select a simulated payment method.
8. Submit the order and display its reference.
9. Demonstrate order tracking and staff operations.
10. Execute the R1–R10 OOP Tour.
11. Demonstrate invalid input and exception handling.
12. Explain the UML diagram and project file structure.

The demonstration sequence must be tested before
the final presentation.

## 9. Testing and Verification

| Requirement | Expected Result | Verification Status |
|---|---|---|
| R1 | Objects are created successfully | Pending |
| R2 | Object state changes correctly | Pending |
| R3 | Invalid attribute values are rejected | Pending |
| R4 | Abstract Payment cannot be instantiated | Pending |
| R5 | Payment subclasses inherit from Payment | Pending |
| R6 | Payment methods provide different behaviour | Pending |
| R7 | Static and class methods execute correctly | Pending |
| R8 | Invalid operations raise appropriate exceptions | Pending |
| R9 | Website features operate correctly | Pending |
| R10 | Modules are organised and integrate correctly | Pending |

Actual test results should be recorded after executing
the application and OOP Tour.

No requirement should be marked as passed without
supporting test evidence.

## 10. Current Limitations

The application is currently undergoing development
and integration.

The following areas require final verification:

- Consistency of exception classes and imports.
- Integration between models.py and storage.py.
- Integration of payment objects into checkout.
- Compatibility between app.js and main.py.
- Order status transitions.
- Execution of the R1–R10 OOP Tour.
- Browser functionality and application testing.
- Consistency between the UML and final source code.

The system is intended for classroom demonstration
and is not designed for production financial transactions.

## 11. Conclusion

The 126 Laksa Ordering and Management System demonstrates
how Object-Oriented Programming can be applied to a
realistic food ordering scenario.

Through classes, objects, encapsulation, abstraction,
inheritance, polymorphism and exception handling,
the project aims to provide an organised and maintainable
application structure.

The separation of the graphical interface, controller,
model classes and database also supports collaboration
among group members.

Final integration and testing will establish whether
the completed application satisfies all R1–R10
requirements.
