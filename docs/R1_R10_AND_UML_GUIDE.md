# 126 Laksa – Lot 180 Hawker Hub

## R1–R10 OOP Source Map and UML Guide

**Course:** KMK2213 Object-Oriented Programming  
**Group:** Borneo Builders  
**Prepared by:** Member 5  
**Status:** Implementation tested; final branch integration pending  
**Testing date:** 10 December 2026

## 1. Project Overview

The 126 Laksa Ordering and Management System is an
educational application developed for Lot 180 Hawker Hub.

The system applies Object-Oriented Programming (OOP)
concepts to represent menu items, hawker stalls, dining
tables, customers, orders and payment transactions.

The browser-based interface supports customer ordering,
simulated payments, order tracking, customer rewards,
voucher redemption, staff management, dining table
management, customer feedback and PDF reports.

The application separates its graphical interface,
controller, model classes and database operations to
improve maintainability and code organisation.

All payments are simulated for educational purposes.
No real financial transactions are performed.

## 2. R1–R10 OOP Requirements

| Requirement | Source Code Evidence | Explanation |
|---|---|---|
| R1 Classes and Objects | `MenuItem`, `DiningTable`, `Stall`, `HawkerHub`, `Customer`, `OrderItem`, `Order` | Classes represent real-world entities and objects represent individual instances of these entities. |
| R2 Constructors and State | `__init__()`, `assign_table()`, `release_table()`, `update_status()` | Constructors initialise object attributes, while methods manage changes in object state. |
| R3 Encapsulation | `_price`, `_seats`, `_quantity`, `_items` | Internal attributes are managed through properties and methods to protect data integrity. |
| R4 Abstraction | `Payment(ABC)`, `process_payment()`, `get_payment_method()` | Abstract methods establish a common interface for payment subclasses. |
| R5 Inheritance | `Payment`, `DigitalPayment`, `CardPayment`, `QRPayment`, `EWalletPayment` | Payment subclasses reuse and extend superclass behaviour. |
| R6 Polymorphism | `process_payment()`, `get_payment_method()` | Different payment objects respond to the same method calls according to their respective implementations. |
| R7 Static and Class Methods | `MenuItem.format_price()`, `MenuItem.from_dict()` | Static and class methods provide reusable formatting and alternative object creation. |
| R8 Exception Handling | `HawkerError`, `TableError`, `StockError`, `PaymentError` | Custom exceptions handle invalid operations and protect business rules. |
| R9 Graphical User Interface | `static/index.html`, `static/style.css`, `static/app.js` | The browser interface supports customer and staff interactions. |
| R10 Code Organisation | `main.py`, `models.py`, `storage.py`, `static/`, `docs/`, `tests/` | The system separates responsibilities into organised modules. |

## 3. Detailed OOP Explanation

### R1 – Classes and Objects

Classes provide templates for creating objects that
represent entities within the hawker hub.

For example, MenuItem represents food or beverages,
DiningTable represents a physical dining table, and
Customer represents a person placing an order.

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

Each object contains its own attributes and behaviour.

The example price is used for demonstration purposes.

### R2 – Constructors and Object State

Constructors initialise object attributes through
the `__init__()` method.

A DiningTable object stores its table number,
seat capacity and availability status.

```python
table = DiningTable(1, 4)

table.assign_table(2)

table.release_table()
```

Assigning the table changes its status from AVAILABLE
to OCCUPIED. Releasing the table returns its status
to AVAILABLE.

The Order class also manages changes in order state
through controlled methods.

### R3 – Encapsulation

Encapsulation protects internal object data and
controls how attributes are modified.

The MenuItem class uses controlled price access
to prevent invalid monetary values.

```python
item.update_price(9.00)
```

An invalid price is rejected:

```python
item.price = -5
```

DiningTable and OrderItem also validate seat capacity
and order quantity.

Python's single underscore represents a non-public
naming convention rather than a strict access restriction.

Encapsulation improves reliability by ensuring that
objects maintain valid internal data.

### R4 – Abstraction

The Payment class uses Python's Abstract Base Class
mechanism to establish a common payment interface.

Its abstract methods include:

- `process_payment()`
- `get_payment_method()`

The abstract Payment class cannot be instantiated
directly while its abstract methods remain unimplemented.

Concrete payment subclasses implement the required
methods according to their respective payment types.

This allows payment operations to be represented
through a consistent interface.

### R5 – Inheritance

Inheritance allows subclasses to reuse attributes
and behaviour defined by their superclasses.

The reviewed payment model contains the following
inheritance structure:

```text
Payment (Abstract)
|
|-- CardPayment
|
|-- DigitalPayment (Abstract)
    |
    |-- QRPayment
    |-- EWalletPayment
```

The custom exception hierarchy also demonstrates
inheritance:

```text
Exception
|
|-- HawkerError
    |
    |-- TableError
    |-- StockError
    |-- PaymentError
```

Inheritance reduces unnecessary duplication and
supports the extension of existing classes.

The hierarchy should be checked against the final
merged source code and approved UML diagram.

### R6 – Polymorphism

Polymorphism allows different objects to respond to
the same method calls through their own implementations.

```python
payments = [
    CardPayment("P001", 9.00, "1234"),
    QRPayment("P002", 9.00, "DEMO-QR"),
    EWalletPayment("P003", 9.00, "Demo Wallet")
]

for payment in payments:
    print(payment.get_payment_method())
    payment.process_payment()
```

The same methods are called for each payment object.

Each subclass identifies its own payment method
and performs its simulated payment operation.

This demonstrates polymorphism through a shared
payment interface.

The OOP Tour demonstrates these model classes.
The website checkout is tested separately through
the application and repository workflows.

### R7 – Static and Class Methods

The MenuItem class provides both static and
class methods.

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
alternative approaches to object creation.

### R8 – Exception Handling

Exception handling allows invalid operations to be
managed in a controlled manner.

```python
try:
    table = DiningTable(2, -4)
except TableError as error:
    print(error)
```

The OOP Tour successfully demonstrated the rejection
of invalid dining table seat capacity.

Custom exceptions represent invalid prices, table
errors, stock errors and payment errors.

Automated tests also provide evidence of validation
and error handling within the tested application.

### R9 – Graphical User Interface

The system provides a browser-based graphical
user interface using HTML, CSS and JavaScript.

The interface consists of:

- `index.html`: Website structure and navigation.
- `style.css`: Website appearance and layout.
- `app.js`: User interactions and API communication.

The application supports the following features:

- Restaurant homepage and information.
- Menu browsing and searching.
- Shopping basket and checkout.
- Simulated payment methods.
- Order references and tracking tokens.
- Customer order tracking and queue status.
- Customer registration and login.
- Membership rewards and voucher redemption.
- Staff login and order management.
- Dining table availability management.
- Customer feedback.
- Customer receipt generation.
- Finance report generation.
- Help and OOP Tour information.

Manual browser testing demonstrated customer rewards,
voucher redemption, order tracking, staff order status
updates and customer feedback retrieval.

The graphical interface must be tested separately
from the terminal-based OOP Tour.

### R10 – Code Organisation

The application separates responsibilities into
different modules.

The model module represents objects and business rules.

The controller handles HTTP requests and communication
between the browser and application backend.

The repository manages persistent application data
using SQLite.

The static directory contains the graphical interface.

The documentation and test directories provide
supporting project information and verification.

This organisation improves readability,
maintainability and collaboration.

## 4. UML Class Relationships

The following diagram represents the principal
relationships in the reviewed domain model.

```mermaid
classDiagram
    HawkerHub o-- Stall : manages
    HawkerHub o-- DiningTable : manages
    Stall o-- MenuItem : contains
    Customer -- Order : places
    Order --> DiningTable : optional table
    Order *-- OrderItem : contains
    OrderItem --> MenuItem : references

    Payment <|-- CardPayment
    Payment <|-- DigitalPayment
    DigitalPayment <|-- QRPayment
    DigitalPayment <|-- EWalletPayment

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
| Association | Order and DiningTable | An order may reference a dining table. |
| Aggregation | HawkerHub and Stall | The hub maintains a collection of stalls. |
| Aggregation | HawkerHub and DiningTable | The hub maintains dining tables. |
| Aggregation | Stall and MenuItem | A stall maintains menu items. |
| Composition | Order and OrderItem | Order items form part of an order. |
| Inheritance | Payment and CardPayment | CardPayment extends Payment. |
| Inheritance | DigitalPayment and QRPayment | QRPayment extends DigitalPayment. |
| Dependency | Handler and Repository | The controller invokes repository operations. |

### UML Visibility and Notation

- `+` represents public attributes and methods.
- `-` represents non-public or internal attributes.
- A hollow triangle represents inheritance.
- A hollow diamond represents aggregation.
- A filled diamond represents composition.
- A dashed arrow represents dependency.

This source map documents the principal OOP domain
classes rather than every supporting application class.

Final UML verification must compare the approved
group diagram with the final merged implementation.

## 5. System Architecture

```text
Customer and Staff
        |
        v
Browser Graphical User Interface
HTML / CSS / JavaScript
        |
        v
main.py
HTTP Server and Application Controller
        |
        +-----------------------+
        |                       |
        v                       v
models.py                  storage.py
OOP Domain Models          Repository
        |                       |
        |                       v
        |                  SQLite Database
        |
        +-- OOP Tour

catalog.json supplies restaurant menu data.
```

The architecture separates user interactions,
application control, object-oriented models and
persistent storage.

The OOP Tour demonstrates the model layer, while
browser and automated tests verify application
behaviour through the implemented workflows.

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
| `main.py` | Application controller, HTTP server, API routes and OOP Tour |
| `models.py` | OOP classes, validation and business rules |
| `storage.py` | Repository and persistent database operations |
| `mainfile.ipynb` | Jupyter Notebook application launcher |
| `catalog.json` | Restaurant menu data |
| `PHOTO_MANIFEST.json` | Photograph information and credits |
| `requirements.txt` | Required Python dependencies |
| `static/index.html` | Website structure |
| `static/style.css` | Website appearance |
| `static/app.js` | Website interactions and API communication |
| `README.md` | Installation and usage instructions |
| `tests/` | Automated application and model testing |
| `docs/` | Supporting project documentation |

## 7. Running the Application

Open Anaconda Prompt or another terminal with
Python available.

Navigate to the project directory.

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the application:

```bash
python main.py
```

Open the following local address:

```text
http://127.0.0.1:8795/
```

Keep the application server running while using
the website.

The application can also be launched through
the provided Jupyter Notebook.

### Running the OOP Tour

```bash
python main.py --tour
```

The OOP Tour demonstrates the project's R1–R10
requirements through model operations, examples
and explanations.

The tour was successfully executed during testing.

R9 requires separate browser testing because
terminal output alone cannot verify graphical
interface functionality.

### Running Automated Tests

```bash
python -m pytest -v
```

Run the command from the project directory.

## 8. Suggested University Demonstration

1. Launch the application.
2. Display the 126 Laksa homepage.
3. Browse the restaurant menu.
4. Add menu items to the shopping basket.
5. Review quantities and total price.
6. Select a fulfilment method.
7. Select a simulated payment method.
8. Submit the order.
9. Display the order reference and tracking token.
10. Demonstrate staff order management.
11. Demonstrate customer order tracking.
12. Display customer rewards and vouchers.
13. Demonstrate dining table management.
14. Display a generated PDF receipt.
15. Execute the R1–R10 OOP Tour.
16. Explain the UML relationships and file structure.
17. Present the automated testing results.

## 9. Testing and Verification

### Automated Testing Results

The automated test suite was executed on the local
member5-ui-oop-tour project copy on 10 December 2026.

Command:

```bash
python -m pytest -v
```

Recorded terminal result:

```text
41 passed, 3 subtests passed in 3.11s
```

| Testing Metric | Result |
|---|---|
| Automated tests passed | 41 |
| Subtests passed | 3 |
| Failed tests reported | 0 |
| Execution time | 3.11 seconds |
| Overall executed test result | Passed |

The results demonstrate that all executed tests
passed in the tested local environment.

They do not establish that every possible input,
security condition or UML relationship has been tested.

### R1–R10 Verification Summary

| Requirement | Verification Evidence |
|---|---|
| R1 | Object creation demonstrated through the OOP Tour and model tests. |
| R2 | Table and order state changes demonstrated through application operations. |
| R3 | Menu encapsulation and controlled attribute validation. |
| R4 | Abstract Payment interface demonstrated in the OOP Tour. |
| R5 | Payment inheritance demonstrated in the OOP Tour; final UML comparison required. |
| R6 | Payment polymorphism demonstrated through shared method calls and automated testing. |
| R7 | Special Laksa object creation and RM 12.00 price formatting observed in the OOP Tour. |
| R8 | Invalid dining table capacity successfully rejected. |
| R9 | Manual browser testing and frontend-related automated tests. |
| R10 | Organised project modules and successful local test execution. |

### Manual Browser Testing

The following observations were recorded during
application testing:

| Feature | Observed Result |
|---|---|
| Customer rewards | Membership details and spending displayed. |
| Voucher redemption | Redeemed voucher displayed with USED status. |
| Order history | Previous customer orders displayed. |
| Order tracking | Valid tracking token retrieved the correct order. |
| Staff management | Order status updates were accepted. |
| Customer tracking updates | QUEUED and PREPARING states displayed. |
| Order completion | Staff interface displayed COLLECTED and Completed. |
| Customer feedback | Submitted feedback displayed in the staff interface. |
| Dining tables | Availability information displayed. |

### Supporting Evidence

The project submission should include:

- Automated test result screenshot.
- OOP Tour output screenshot.
- Customer interface screenshots.
- Staff interface screenshots.
- Order tracking screenshots.
- Generated customer receipt PDF.
- Generated finance report PDF.
- GitHub contribution evidence.
- Individual Bug Diaries.

Actual screenshots and generated documents should
be retained as supporting evidence.

## 10. System Limitations

The application is designed for university coursework
and classroom demonstration.

Its limitations include:

- Payment transactions are simulated.
- No real banking or payment gateway is connected.
- The application is intended for a controlled
  demonstration environment.
- Production-level security has not been established.
- Local tracking links require access to the
  running application server.
- Automated tests cover defined test cases rather
  than every possible operating condition.
- Final UML comparison and branch integration
  must be completed before submission.
- Automated tests must be repeated after integration.

These limitations define the educational scope
of the application.

## 11. Conclusion

The 126 Laksa Ordering and Management System
demonstrates the practical application of
Object-Oriented Programming within a realistic
food ordering and management scenario.

The system incorporates classes and objects,
constructors, encapsulation, abstraction,
inheritance, polymorphism, static and class
methods, and exception handling.

The browser-based interface supports customer
and staff operations, while the repository
provides persistent application storage.

The successful execution of the OOP Tour and
the recorded result of 41 passed automated tests
and 3 passed subtests provide evidence of the
tested implementation.

Final branch integration, UML verification and
post-integration testing are required before
the project is submitted as the final version.
