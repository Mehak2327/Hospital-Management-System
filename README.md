# 🏥 Hospital Management System

A **console-based Hospital Management System** built with **Python, MySQL, PyMySQL, and Matplotlib** to manage patients, doctors, room allocation, billing, administrative operations, emergency-care workflows, and hospital analytics through a structured role-based menu.

The system automatically creates the core `hospital` database and tables and provides dedicated portals for **Patients, Doctors, Administrators, and Emergency Operations**. It also includes a **Hospital Analytics Center** with category-wise visual analytics that runs directly in **Spyder** without Streamlit or a separate dashboard application.

---

## 📌 Overview

The Hospital Management System is a database-driven application designed to simplify and manage common hospital operations from a centralized MySQL database.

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
- SQL queries, joins, constraints, and transactions
- Database-side stored procedures/functions for emergency workflows
- Hospital analytics and visual reporting using MySQL data + Matplotlib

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

The regular registration workflow can match patients with doctors based on medical condition/specialization and available doctor capacity.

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
- Open the Hospital Analytics Center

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

# 📊 Hospital Analytics Center

The Administrative Panel includes a dedicated **Hospital Analytics Center**. Selecting:

```text
3. Administrative Panel
14. Hospital Analytics Dashboard
```

opens the following analytics categories:

```text
1. Patient Analytics
2. Doctor Analytics
3. Department Analytics
4. Disease Analytics
5. Room & Bed Analytics
6. Billing & Revenue Analytics
7. Executive Hospital Dashboard
8. Back to Administrative Panel
```

### 👤 Patient Analytics

Includes visual analysis of:

- Admissions by year
- Monthly/seasonal admission patterns
- Patient age distribution
- Gender distribution
- Current vs discharged patient status
- Patient/coverage-related summaries

### 👨‍⚕️ Doctor Analytics

Includes:

- Top doctor workload
- Department workload supported by doctors
- Experience vs patient-load analysis
- Average consultation fee by department

### 🏥 Department Analytics

Includes:

- Patient volume by department
- Department revenue
- Average length of stay
- Patient volume vs revenue relationship

### 🩺 Disease Analytics

Includes:

- Top clinical conditions
- Disease trends across years
- Department-wise disease distribution
- Disease burden comparisons

### 🛏️ Room & Bed Analytics

Includes:

- Current occupancy across hospital rooms
- Bed-capacity utilization
- Historical admissions handled by room

The regular hospital configuration uses **10 rooms with a capacity of 5 patients per room (50 beds)**.

### 💰 Billing & Revenue Analytics

Includes:

- Revenue by year
- Revenue composition
- Collected vs pending revenue
- Average/minimum/maximum bill summaries
- Room charges vs doctor fees

### 📈 Executive Hospital Dashboard

The executive dashboard combines major hospital KPIs and visual summaries such as:

- Total patients
- Total doctors
- Current census
- Bed occupancy
- Total revenue
- Collection rate
- Average length of stay
- Admission growth
- Seasonal admission demand
- Top clinical conditions
- Department patient volume
- Billing status
- Patient gender mix
- Disease burden across years
- Admission intensity heatmap
- Room utilization
- Doctor workload
- Department revenue

All analytics are generated directly from MySQL data and displayed using **Matplotlib**, making the system suitable for execution from **Spyder** without Streamlit.

---

## 🧪 Built-in Synthetic Demonstration Dataset

The application includes a large built-in synthetic dataset intended for **academic demonstration and analytics visualization**.

The current dataset generation creates:

- **60 doctors**
- **10,000 patients**
- Patient records spanning **2021 to September 2026**
- Realistic hospital departments and clinical conditions
- Doctor-patient assignments
- Historical room allocations
- Current hospital census of approximately **45/50 beds** in the demonstration dataset
- Billing records for historical/discharged patients
- Paid and pending payment statuses
- Variable lengths of stay
- Department-specific workload and revenue patterns
- Seasonal and year-wise admission variation

The synthetic dataset uses reserved IDs such as:

```text
Doctors   : D101 – D160
Patients  : P10001 – P20000
```

The sample-data function first clears existing demonstration hospital records in a foreign-key-safe order and then reloads the clean synthetic dataset. **Database tables and database-side PL/SQL objects are preserved; records are refreshed.**

> ⚠️ The built-in dataset is synthetic and should be used only for academic/testing/demo purposes. It must not be presented as real hospital data.

---

## 💳 Billing & Discharge Management

The system calculates patient billing using:

- Room charges
- Doctor consultation fees
- Total amount
- Payment status

For regular patients, room charges are calculated based on the length of stay, with the current implementation using a fixed **₹500 per day** room charge.

The discharge workflow validates admission/discharge dates and records billing information in the database.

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
                         ┌────────────────────────────┐
                         │   Hospital Management      │
                         │          System            │
                         └──────────────┬─────────────┘
                                        │
          ┌─────────────────────────────┼─────────────────────────────┐
          │                             │                             │
          ▼                             ▼                             ▼
   Patient Portal                Doctor Portal                Admin Panel
          │                             │                             │
          │                             │                             ├── Hospital Analytics
          │                             │                             │     ├── Patient
          │                             │                             │     ├── Doctor
          │                             │                             │     ├── Department
          │                             │                             │     ├── Disease
          │                             │                             │     ├── Room & Bed
          │                             │                             │     ├── Billing & Revenue
          │                             │                             │     └── Executive Dashboard
          └─────────────────────────────┼─────────────────────────────┘
                                        │
                                        ▼
                               ┌────────────────┐
                               │ MySQL Database │
                               └───────┬────────┘
                                       │
                                       ▼
                              ┌──────────────────┐
                              │ Emergency Portal │
                              └────────┬─────────┘
                                       │
                    ┌──────────────────┼──────────────────┐
                    ▼                  ▼                  ▼
             Emergency Patient   Doctor Assignment   Room / Billing
```

---

## 🧰 Technology Stack

| Technology | Usage |
|---|---|
| **Python** | Application logic and console interface |
| **MySQL** | Database management and persistent storage |
| **PyMySQL** | Python-to-MySQL database connectivity |
| **Matplotlib** | Hospital analytics and visualization |
| **SQL** | Database creation, queries, joins, updates and constraints |
| **Stored Procedures / Functions** | Emergency-care database operations |
| **Spyder** | Development and execution environment |
| **Git & GitHub** | Version control and project management |

---

## 📂 Project Structure

```text
Hospital-Management-System/
│
├── dbms_final_pl_sql.py
└── README.md
```

The project is intentionally kept as a **single Python application file**. The analytics functionality is integrated into the same file rather than being moved into a separate dashboard application.

> The emergency module references database-side procedures/functions. Depending on the database setup, the required PL/SQL/MySQL-compatible stored objects may need to be created separately.

---

## ⚙️ Prerequisites

Before running the project, make sure you have:

- **Python 3.x**
- **MySQL Server**
- **pip**
- **Spyder** or another Python IDE
- A MySQL user with permission to create and modify databases/tables

Install the required Python packages:

```bash
pip install pymysql matplotlib
```

If you are using Anaconda/Spyder, make sure the packages are installed in the same Python environment used by Spyder.

---

## 🚀 Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/Mehak2327/Hospital-Management-System.git
cd Hospital-Management-System
```

### 2. Install Python dependencies

```bash
pip install pymysql matplotlib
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
    password="YOUR_MYSQL_PASSWORD",
    database="hospital"
)
```

**Do not commit real database passwords to a public repository.**

### 4. Start MySQL Server

Make sure the MySQL server is running before starting the application.

The application creates the `hospital` database automatically if it does not already exist.

### 5. Run the application

From Spyder, open the Python file and run it.

Alternatively:

```bash
python dbms_final_pl_sql.py
```

---

## 🖥️ Main Menu

When the application starts, it provides five main choices:

```text
=== HOSPITAL MANAGEMENT SYSTEM ===

1. Patient Portal
2. Doctor Portal
3. Administrative Panel
4. Emergency Portal (Entirely through PL/SQL)
5. Exit
```

Each portal provides its own menu-driven operations.

---

## 📊 Accessing Analytics

From the main menu:

```text
3. Administrative Panel
```

Then:

```text
14. Hospital Analytics Dashboard
```

The analytics center provides category-wise analysis instead of opening all graphs at once.

For the first analytics run, if the reserved demonstration dataset is not present, the application can automatically load the **10,000-patient synthetic dataset** before generating the analytics.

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
- Record archival before removal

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
- Healthcare analytics and visualization
- Data-driven reporting from relational database records

---

## 🔮 Future Enhancements

Possible future improvements include:

- Secure authentication and authorization
- Environment-variable based database configuration
- Dedicated SQL schema and stored-procedure files
- Appointment scheduling
- Prescription management
- Medical-history tracking
- Search and filtering
- Automated database backups
- Docker-based deployment
- Web/mobile interface for hospital staff and patients
- Advanced predictive analytics using machine learning

---

## 👩‍💻 Author

**Mehak**  
B.Tech — Computer Engineering

GitHub: [@Mehak2327](https://github.com/Mehak2327)

---

## 📄 License

This project is intended for **academic and educational purposes**.

If you plan to use or distribute the project commercially, add an appropriate open-source or proprietary license.
