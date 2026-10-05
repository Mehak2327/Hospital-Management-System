# 🏥 Hospital Management System

A **console-based Hospital Management System** built with **Python and MySQL** to manage patients, doctors, room allocation, billing, administrative operations, and emergency-care workflows through a structured role-based menu.

The system automatically creates the core hospital database and tables and provides dedicated portals for **Patients, Doctors, Administrators, and Emergency Operations**.

---

## 📌 Overview

The Hospital Management System is designed to simplify common hospital operations through a centralized database-driven application.

It supports:

- Patient registration and identification
- Doctor registration and patient assignment
- Doctor availability and workload management
- Room allocation and room changes
- Patient admission and discharge
- Automated billing and payment-status tracking
- Patient and doctor archival/removal
- Administrative monitoring
- Emergency patient registration and assignment
- Emergency doctor and room management
- Emergency billing and queue monitoring
- Database-backed record management using MySQL

---

## ✨ Key Features

### 👤 Patient Portal

Patients can:

- Register as a new patient
- Retrieve their Patient ID
- View assigned doctors
- View room allocation
- Request discharge
- Receive automatically generated patient IDs

The system can also match patients with doctors based on their medical condition/specialization and doctor capacity.

### 👨‍⚕️ Doctor Portal

Doctors can:

- Register with professional details
- Retrieve their Doctor ID
- View assigned patients
- Specify specialization, department, qualification, experience, and consultation fee
- Receive automatic patient assignments based on specialization and available capacity

### 🛠️ Administrative Panel

Administrators can:

- View all patients
- View all doctors
- View room allocations
- View available doctors
- View unallocated patients
- View currently hospitalized patients
- View discharged patients
- Remove patients
- Remove doctors
- Allocate rooms
- Change patient rooms
- View removed patients
- View removed doctors

Removed patient and doctor records are archived in dedicated tables instead of being immediately lost.

### 🚑 Emergency Portal

The emergency module provides dedicated workflows for:

- Registering emergency patients
- Viewing emergency assignments
- Discharging emergency patients
- Registering emergency doctors
- Viewing emergency doctors
- Viewing current emergency patients
- Viewing discharged emergency patients
- Viewing emergency room allocations
- Generating emergency bills
- Viewing emergency billing records
- Monitoring the emergency queue
- Monitoring emergency doctor workload

The emergency workflow integrates with database-side procedures/functions used by the application.

---

## 💳 Billing & Discharge Management

The system calculates patient billing using:

- Room charges
- Doctor consultation fees
- Total amount
- Payment status

For regular patients, room charges are calculated based on the length of stay, with the current implementation using a fixed **₹500 per day** room charge.

The discharge workflow also validates admission/discharge dates and records billing information in the database.

---

## 🗄️ Database Design

The application automatically creates the `hospital` database and core tables when started.

### Core Tables

| Table | Purpose |
|---|---|
| `Doctor` | Stores doctor profiles, specialization, fees, experience and department information |
| `Patient` | Stores patient details and doctor assignments |
| `Room_Allocation` | Tracks patient rooms, admission dates and discharge dates |
| `Billing` | Stores room charges, doctor fees, totals and payment status |
| `Removed_Patients` | Archives removed patient records |
| `Removed_Doctors` | Archives removed doctor records |

The emergency module additionally works with database entities such as:

- `Emergency_Patient`
- `Emergency_Doctor`
- `Emergency_Assignment`
- `Emergency_Room`
- `Emergency_Discharge`
- `Emergency_Billing`
- `Emergency_Alert`

---

## 🔄 System Workflow

```text
                    ┌─────────────────────────┐
                    │  Hospital Management     │
                    │        System            │
                    └────────────┬────────────┘
                                 │
              ┌──────────────────┼──────────────────┐
              │                  │                  │
              ▼                  ▼                  ▼
       Patient Portal      Doctor Portal     Admin Panel
              │                  │                  │
              └──────────────────┼──────────────────┘
                                 │
                                 ▼
                         MySQL Database
                                 │
                                 ▼
                        Emergency Portal
                                 │
               ┌─────────────────┼─────────────────┐
               ▼                 ▼                 ▼
        Emergency Patient   Doctor Assignment   Room/Billing
```

---

## 🧰 Technology Stack

| Technology | Usage |
|---|---|
| **Python** | Application logic and console interface |
| **MySQL** | Database management and persistent storage |
| **PyMySQL** | Python-to-MySQL database connectivity |
| **SQL** | Database creation, queries, joins, updates and constraints |
| **Stored Procedures / Functions** | Emergency-care database operations |
| **Git & GitHub** | Version control and project management |

---

## 📂 Project Structure

```text
Hospital-Management-System/
│
├── dbms_final_pl_sql.py
└── README.md
```

> The current repository contains the main Python application file and this documentation. Additional database-side scripts may be required for the emergency procedures/functions referenced by the application.

---

## ⚙️ Prerequisites

Before running the project, make sure you have:

- **Python 3.x**
- **MySQL Server**
- **pip**
- A MySQL user with permission to create and modify databases/tables

---

## 🚀 Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/Mehak2327/Hospital-Management-System.git
cd Hospital-Management-System
```

### 2. Install the Python dependency

```bash
pip install pymysql
```

### 3. Configure MySQL credentials

The application currently connects to MySQL using credentials defined in the Python file.

Update the connection settings in:

```text
dbms_final_pl_sql.py
```

For example:

```python
pymysql.connect(
    host="localhost",
    user="root",
    password="YOUR_MYSQL_PASSWORD"
)
```

**Do not commit real database passwords to public repositories.**

### 4. Start MySQL Server

Make sure your MySQL server is running before starting the application.

The application creates the `hospital` database automatically if it does not already exist.

### 5. Run the application

```bash
python dbms_final_pl_sql.py
```

---

## 🖥️ Main Menu

When the application starts, it provides four major modules:

```text
=== HOSPITAL MANAGEMENT SYSTEM ===

1. Patient Portal
2. Doctor Portal
3. Administrative Panel
4. Emergency Portal
5. Exit
```

Each portal provides its own set of operations through a menu-driven console interface.

---

## 🧪 Sample Data

The application includes a sample-data function that can populate the database with example doctor and patient records for testing and demonstration.

The sample data includes:

- Doctor records across multiple specializations
- Sample patient records
- Doctor-patient assignments
- Room allocation records

Use sample data only in a development/testing database.

---

## 🔐 Data Integrity & Validation

The system uses database constraints and application-level validation for data consistency, including:

- Primary keys
- Foreign keys
- Required fields
- Age validation
- Contact-number validation
- Room-number validation
- Doctor capacity limits
- Room capacity limits
- Admission/discharge date validation
- Patient and doctor existence checks
- Payment-status tracking

---

## 🎯 Project Objectives

The project demonstrates practical implementation of:

- Relational database design
- SQL queries and joins
- Foreign-key relationships
- CRUD operations
- Database normalization concepts
- Python database connectivity
- Transaction handling
- Stored procedure/function integration
- Role-based application workflows
- Hospital resource management
- Billing and record archival

---

## 🔮 Future Enhancements

Possible improvements include:

- Web-based interface using Flask/FastAPI
- Secure authentication and authorization
- Environment-variable based database configuration
- Dedicated SQL schema and stored-procedure files
- Hospital staff dashboard
- Appointment scheduling
- Prescription management
- Medical-history tracking
- Search and filtering
- Reporting and analytics dashboard
- Automated database backups
- Docker-based deployment

---

## 👩‍💻 Author

**Mehak**  
B.Tech — Computer Engineering

GitHub: [@Mehak2327](https://github.com/Mehak2327)

---

## 📄 License

This project is intended for **academic and educational purposes**.

If you plan to use or distribute the project commercially, add an appropriate open-source or proprietary license.
