
# 126 Laksa – Lot 180 Hawker Hub

## KMK2213 Object-Oriented Programming

| Project Information | Details |
|---|---|
| University | Universiti Malaysia Sarawak (UNIMAS) |
| Course | KMK2213 Object-Oriented Programming |
| Group | Borneo Builders |
| Project | 126 Laksa Ordering and Management System |
| Programming Language | Python |
| User Interface | HTML, CSS and JavaScript |
| Database | SQLite (integration pending verification) |
| Project Status | Development and integration in progress |

## 1. Project Overview

The 126 Laksa Ordering and Management System is an educational application developed for Lot 180 Hawker Hub as part of the KMK2213 Object-Oriented Programming course.

The project applies Object-Oriented Programming concepts to a realistic food ordering and management scenario. It represents menu items, hawker stalls, dining tables, customers, orders and payment transactions using Python classes and objects.

The application provides a browser-based interface designed to allow customers to browse the menu, select food and beverages, place orders and complete simulated payment transactions.

The system is developed for academic demonstration purposes and does not process real financial transactions.

## 2. Project Objectives

- Apply Object-Oriented Programming concepts in a practical application.
- Develop a user-friendly food ordering interface.
- Manage menu items, customers, dining tables and orders.
- Demonstrate different payment methods using polymorphism.
- Validate user input through encapsulation and exception handling.
- Organise application components into maintainable modules.
- Demonstrate the R1-R10 OOP requirements.
- Support collaboration through GitHub version control.

## 3. System Features

The following features form the intended scope of the application. Their final functionality will be confirmed through integration and testing.

### Customer Features

- Browse available food and beverages.
- View menu item descriptions, prices and photographs.
- Add menu items to a shopping basket.
- Update item quantities.
- Review the total order amount.
- Select self-collection or table delivery.
- Select a simulated payment method.
- Submit an order.
- Track order status.

### Staff Features

- View customer orders.
- Manage menu information.
- Monitor dining table availability.
- Update order status.
- Support order preparation and completion.

### Payment Features

The payment component demonstrates different payment methods through Object-Oriented Programming.

- Card payment.
- QR payment.
- E-wallet payment.

All payment operations are simulated for educational purposes.

### Additional Prototype Features

The original SANTAPAN SARAWAK prototype also contains functionality related to customer membership, loyalty points, vouchers, PDF receipts, finance reports and feedback.

These features are subject to compatibility checks and are not considered verified features of the updated 126 Laksa system until final integration is completed.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend logic and OOP implementation |
| HTML | Website structure |
| CSS | Website styling and responsive design |
| JavaScript | User interactions and API communication |
| SQLite | Persistent application data |
| JSON | Menu catalogue and photo information |
| Jupyter Notebook | Application launcher |
| GitHub | Version control and collaboration |
| Mermaid | UML and system architecture diagrams |

## 5. Object-Oriented Programming Requirements

| Requirement | OOP Concept | Application Example |
|---|---|---|
| R1 | Classes and Objects | MenuItem, DiningTable, Customer and Order |
| R2 | Constructors and Object State | Object initialisation and table status |
| R3 | Encapsulation | Menu prices, seat capacity and order quantity validation |
| R4 | Abstraction | Abstract Payment class |
| R5 | Inheritance | Concrete payment subclasses |
| R6 | Polymorphism | Different implementations of payment methods |
| R7 | Static and Class Methods | Price formatting and object creation |
| R8 | Exception Handling | Handling invalid prices, quantities and operations |
| R9 | Graphical User Interface | Browser-based ordering interface |
| R10 | Code Organisation | Separation of models, controller, storage and interface |

Detailed explanations, source mappings and UML relationships are available in:

[ R1-R10 OOP Source Map and UML Guide ](docs/R1_R10_AND_UML_GUIDE.md)

The final implementation must be verified against the assignment requirements and approved UML diagram.

## 6. System Architecture

```text
              Customer / Staff
                     |
                     v
              Browser Interface
         (HTML, CSS and JavaScript)
                     |
                     v
             Python Controller
                  main.py
                     |
       +-------------+-------------+
       |             |             |
       v             v             v
   OOP Models     Storage     Menu Catalogue
   models.py     storage.py    catalog.json
                     |
                     v
              SQLite Database
```

The graphical user interface handles user interactions, while the Python controller processes requests and communicates with the model and storage components.

The diagram represents the intended architecture. Full integration remains subject to verification.

## 7. Project File Structure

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
|   |-- app.js
|   |-- style.css
|   |-- photos/
|
|-- docs/
|   |-- R1_R10_AND_UML_GUIDE.md
|
|-- tests/
```

| File | Responsibility |
|---|---|
| main.py | Application controller, API routes and OOP Tour |
| models.py | OOP classes and business rules |
| storage.py | Database operations and persistent storage |
| mainfile.ipynb | Notebook-based application launcher |
| catalog.json | Menu catalogue data |
| PHOTO_MANIFEST.json | Photograph information and credits |
| requirements.txt | Python dependencies |
| index.html | Website structure |
| app.js | Website functionality |
| style.css | Website appearance |
| docs/ | Project documentation |
| tests/ | Application testing |

The file structure will be updated if additional modules are introduced during final integration.

## 8. Installation and Running the Application

### Prerequisites

- Python 3
- pip
- A modern web browser
- Jupyter Notebook for notebook-based execution

### Step 1: Obtain the Project

Clone the GitHub repository or download the project as a ZIP file.

```bash
git clone https://github.com/eviaaee/KMK2213-OOP-Borneo-Builders.git
```

Access to the repository is required if it is private.

### Step 2: Open the Project Folder

```bash
cd KMK2213-OOP-Borneo-Builders
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Start the Application

```bash
python main.py
```

### Step 5: Open the Website

Open the following intended local address in a web browser:

```text
http://127.0.0.1:8795/
```

Keep the Python application running while using the website.

### Alternative: Jupyter Notebook

Open `mainfile.ipynb` and follow the notebook's application launch instructions.

The notebook launcher and server commands must be verified after the backend components are fully integrated.

## 9. R1-R10 OOP Tour

The OOP Tour is designed to demonstrate the ten Object-Oriented Programming requirements through the project's Python classes.

Run the following command:

```bash
python main.py --tour
```

The intended output contains labelled demonstrations:

```text
[R1] Classes and Objects
[R2] Constructors and Object State
[R3] Encapsulation
[R4] Abstraction
[R5] Inheritance
[R6] Polymorphism
[R7] Static and Class Methods
[R8] Exception Handling
[R9] Graphical User Interface
[R10] Code Organisation
```

The output above represents the expected demonstration structure rather than confirmed execution results.

Actual results will be recorded after testing the integrated application.

## 10. Group Member Responsibilities

| Member | Responsibility |
|---|---|
| Member 1 | Menu items, hawker stalls, dining tables, hub classes and menu catalogue |
| Member 2 | Customer, Order and OrderItem classes |
| Member 3 | Payment classes, inheritance, polymorphism and custom exceptions |
| Member 4 | SQLite storage, database integration and Jupyter Notebook launcher |
| Member 5 | Application controller, graphical user interface, OOP Tour, documentation and integration testing |

Each member contributes to the project through GitHub branches and commits.

## 11. Testing and Verification

The application will undergo testing to ensure that its components work together correctly.

| Test | Expected Result | Status |
|---|---|---|
| Menu item creation | Valid objects are created | Pending |
| Invalid menu price | Invalid price is rejected | Pending |
| Dining table validation | Invalid capacity is rejected | Pending |
| Order creation | Customer order is created | Pending |
| Order calculation | Total amount is calculated correctly | Pending |
| Payment processing | Simulated payment is processed | Pending |
| Exception handling | Invalid operations are handled | Pending |
| Website navigation | Pages and buttons operate correctly | Pending |
| Database persistence | Application data is saved and retrieved | Pending |
| OOP Tour | R1-R10 demonstrations execute correctly | Pending |
| UML consistency | Diagram matches the final implementation | Pending |

Actual test results will be updated following final integration.

## 12. Photographs and Ethical Considerations

Menu photographs are used for educational demonstration purposes.

Representative images must not be presented as verified photographs of actual 126 Laksa dishes unless their identity and source have been confirmed.

Photograph sources and attribution should be recorded in `PHOTO_MANIFEST.json`.

All demonstration prices, customer information and simulated payment records must be treated as educational data unless verified otherwise.

Real customer passwords, payment credentials and private information must not be committed to the public repository.

## 13. Project Limitations

- The application is intended for academic demonstration.
- No real payment gateway is connected.
- Final database integration requires verification.
- Menu photographs and prices require source confirmation.
- Website functionality requires browser testing.
- Compatibility between the controller, models and storage components must be confirmed.
- The final UML diagram must match the completed Python implementation.
- Prototype authentication mechanisms are not suitable for production deployment.

## 14. Project Documentation

The project documentation includes or will include:

- R1-R10 OOP Source Map and UML Guide.
- Project README.
- UML class diagram.
- System architecture diagram.
- Testing and verification records.
- Individual Bug Diaries.
- GitHub contribution evidence.
- Final Project Pack.

## 15. Acknowledgements

This project is developed by the Borneo Builders group as part of the KMK2213 Object-Oriented Programming course at Universiti Malaysia Sarawak.

The group acknowledges the original educational prototype used as the foundation for developing the updated 126 Laksa Ordering and Management System.

## 16. Conclusion

The 126 Laksa Ordering and Management System demonstrates how Object-Oriented Programming can be applied to a realistic food ordering scenario.

Through classes, objects, encapsulation, abstraction, inheritance, polymorphism and exception handling, the project aims to provide an organised and maintainable application structure.

The separation of the graphical interface, controller, model classes and storage components also supports effective collaboration among group members.

Final integration and testing will determine whether the completed application satisfies all R1-R10 requirements.

---

**126 Laksa – Lot 180 Hawker Hub**

**Developed by Borneo Builders**

**KMK2213 Object-Oriented Programming | UNIMAS**

*For academic and educational demonstration purposes only.*
