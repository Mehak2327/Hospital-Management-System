import pymysql
import matplotlib.pyplot as plt

from datetime import datetime

# Function to create the hospital database
def create_database():
    conn = pymysql.connect(host='localhost', user='root', password='mehak')
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS hospital")
    conn.commit()
    conn.close()

def connect_db():
    return pymysql.connect(host='localhost', user='root', password='mehak', database='hospital')

def create_tables():
    conn = connect_db()
    cursor = conn.cursor()
    
    # Doctor table
    cursor.execute('''CREATE TABLE IF NOT EXISTS Doctor (
        Doctor_ID VARCHAR(10) PRIMARY KEY,
        Name VARCHAR(100) NOT NULL,
        Specialization VARCHAR(100),
        Fee DECIMAL(10,2) DEFAULT 500.00,
        Contact VARCHAR(10) CHECK (LENGTH(Contact) = 10),
        Department VARCHAR(100),
        Qualification VARCHAR(100),
        Date_of_Joining DATE,
        Experience INT)''')

    # Check/Add Fee column
    cursor.execute('''SELECT COUNT(*) FROM information_schema.COLUMNS 
                   WHERE TABLE_SCHEMA = 'hospital' 
                   AND TABLE_NAME = 'Doctor' 
                   AND COLUMN_NAME = 'Fee' ''')
    if cursor.fetchone()[0] == 0:
        cursor.execute('''ALTER TABLE Doctor ADD COLUMN Fee DECIMAL(10,2) DEFAULT 500.00''')

    # Patient table with Disease and Doctor_ID
    cursor.execute('''CREATE TABLE IF NOT EXISTS Patient (
        Patient_ID VARCHAR(10) PRIMARY KEY,
        Name VARCHAR(100) NOT NULL,
        Age INT CHECK (Age > 0),
        Gender VARCHAR(10),
        Address TEXT,
        Contact VARCHAR(10) CHECK (LENGTH(Contact) = 10),
        Blood_Type VARCHAR(5),
        Emergency_Contact VARCHAR(10) CHECK (LENGTH(Emergency_Contact) = 10),
        Insurance_Details TEXT,
        Disease VARCHAR(100),
        Doctor_ID VARCHAR(10),
        FOREIGN KEY (Doctor_ID) REFERENCES Doctor(Doctor_ID))''')

    # Check/Add Disease & Doctor_ID columns
    for column in ['Disease', 'Doctor_ID']:
        cursor.execute(f'''SELECT COUNT(*) FROM information_schema.COLUMNS 
                       WHERE TABLE_SCHEMA = 'hospital' 
                       AND TABLE_NAME = 'Patient' 
                       AND COLUMN_NAME = '{column}' ''')
        if cursor.fetchone()[0] == 0:
            dtype = 'VARCHAR(100)' if column == 'Disease' else 'INT'
            cursor.execute(f'''ALTER TABLE Patient ADD COLUMN {column} {dtype}''')
  # Removed_Patients table (new)
    cursor.execute('''CREATE TABLE IF NOT EXISTS Removed_Patients (
        Patient_ID VARCHAR(10) PRIMARY KEY,  # Changed to VARCHAR
        Name VARCHAR(100) NOT NULL,
        Age INT,
        Gender VARCHAR(10),
        Address TEXT,
        Contact VARCHAR(10),
        Blood_Type VARCHAR(5),
        Emergency_Contact VARCHAR(10),
        Insurance_Details TEXT,
        Disease VARCHAR(100),
        Doctor_ID VARCHAR(10),  # Changed to VARCHAR
        Removal_Date DATE)''')  
# Removed_Doctors table (new)
    cursor.execute('''CREATE TABLE IF NOT EXISTS Removed_Doctors (
        Doctor_ID VARCHAR(10) PRIMARY KEY,  # Changed to VARCHAR
        Name VARCHAR(100) NOT NULL,
        Specialization VARCHAR(100),
        Fee DECIMAL(10,2),
        Contact VARCHAR(10),
        Department VARCHAR(100),
        Qualification VARCHAR(100),
        Date_of_Joining DATE,
        Experience INT,
        Removal_Date DATE)''')

    # Room Allocation table
    # Room Allocation table
    cursor.execute('''CREATE TABLE IF NOT EXISTS Room_Allocation (
    Room_ID INT AUTO_INCREMENT PRIMARY KEY,
    Room_Number INT CHECK (Room_Number BETWEEN 1 AND 10),
    Patient_ID VARCHAR(10),  # Removed UNIQUE constraint
    Admission_Date DATE,
    Discharge_Date DATE DEFAULT NULL,
    FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID))''')

    # Billing table
    cursor.execute('''CREATE TABLE IF NOT EXISTS Billing (
        Bill_ID INT AUTO_INCREMENT PRIMARY KEY,
        Patient_ID VARCHAR(10),  # Changed to VARCHAR
        Room_Charges DECIMAL(10,2),
        Doctor_Fees DECIMAL(10,2),
        Total_Amount DECIMAL(10,2),
        Payment_Status VARCHAR(20) DEFAULT 'Pending',
        FOREIGN KEY (Patient_ID) REFERENCES Patient(Patient_ID))''')

    conn.commit()
    conn.close()

# ==================== PATIENT FUNCTIONS ====================
def generate_doctor_id():
    conn = connect_db()
    cursor = conn.cursor()
    
    # Get the maximum numeric part from existing Doctor IDs
    cursor.execute("""
        SELECT MAX(CAST(SUBSTRING(Doctor_ID, 2) AS UNSIGNED)) 
        FROM Doctor
    """)
    max_id = cursor.fetchone()[0]
    conn.close()
    
    # Start from D1 if no doctors exist
    if max_id is None:
        return "D1"
    
    # Increment and format with leading D
    return f"D{max_id + 1}"
def generate_patient_id():
    conn = connect_db()
    cursor = conn.cursor()
    
    # Get the maximum numeric part from existing Patient IDs
    cursor.execute("""
        SELECT MAX(CAST(SUBSTRING(Patient_ID, 2) AS UNSIGNED)) 
        FROM Patient
    """)
    max_id = cursor.fetchone()[0]
    conn.close()
    
    # Start from P1 if no patients exist
    if max_id is None:
        return "P1"
    
    # Increment and format with leading P
    return f"P{max_id + 1}"

def register_patient():
    conn = connect_db()
    cursor = conn.cursor()
    
    print("\n-- New Patient Registration --")
    
    # Automatically generate Patient ID (P1, P2, etc.)
    patient_id = generate_patient_id()
    
    # Collect patient details
    details = [
        patient_id,  # Add generated ID
        input("Full Name: ").strip(),
        int(input("Age: ")),
        input("Gender: ").strip(),
        input("Address: ").strip(),
        input("Contact (10 digits): ").strip(),
        input("Blood Type: ").strip().upper(),
        input("Emergency Contact (10 digits): ").strip(),
        input("Insurance Details: ").strip(),
        input("Medical Condition/Disease: ").strip().lower()
    ]
    
    disease = details[-1]
    
    # Assign a doctor (if available)
    cursor.execute('''SELECT d.Doctor_ID, d.Fee 
                   FROM Doctor d
                   LEFT JOIN Patient p ON d.Doctor_ID = p.Doctor_ID
                   WHERE LOWER(d.Specialization) = %s
                   GROUP BY d.Doctor_ID
                   HAVING COUNT(p.Patient_ID) < 3
                   ORDER BY d.Experience DESC
                   LIMIT 1''', (disease,))
    doctor = cursor.fetchone()
    
    # Insert patient with or without doctor
    cursor.execute('''INSERT INTO Patient 
        (Patient_ID, Name, Age, Gender, Address, Contact, Blood_Type, 
         Emergency_Contact, Insurance_Details, Disease, Doctor_ID)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)''', 
        details + [doctor[0] if doctor else None])  # Add Doctor_ID if available
    
    if doctor:
        print(f"Doctor {doctor[0]} assigned successfully!")
    else:
        print(f"! No doctor found for '{disease}'. Will auto-assign later.")

    # Room allocation
    if input("Require hospitalization? (yes/no): ").lower() == 'yes':
        cursor.execute('''SELECT Room_Number FROM (
            SELECT Room_Number, COUNT(Patient_ID) as occupants 
            FROM Room_Allocation 
            WHERE Discharge_Date IS NULL
            GROUP BY Room_Number
            HAVING occupants < 5
        ) AS available_rooms LIMIT 1''')
        
        room = cursor.fetchone()
        room_number = room[0] if room else None
        
        if not room_number:
            cursor.execute("SELECT COALESCE(MAX(Room_Number), 0) FROM Room_Allocation")
            room_number = cursor.fetchone()[0] + 1
        
        date_choice = input("Use today's date? (yes/no): ").lower()
        admission_date = datetime.now().date() if date_choice == 'yes' else input("Enter date (YYYY-MM-DD): ")
        
        cursor.execute('''INSERT INTO Room_Allocation 
                       (Room_Number, Patient_ID, Admission_Date)
                       VALUES (%s, %s, %s)''', 
                       (room_number, patient_id, admission_date))

    conn.commit()
    print(f"Patient registered! ID: {patient_id}")
    conn.close()

def drop_all_tables():
    conn = connect_db()
    cursor = conn.cursor()
    
    # List of all tables in your database
    tables = [
        "Billing",
        "Room_Allocation",
        "Patient",
        "Doctor",
        "Removed_Patients",
        "Removed_Doctors"
    ]
    
    # Drop each table
    for table in tables:
        try:
            cursor.execute(f"DROP TABLE IF EXISTS {table}")
            print(f"✅ Dropped table: {table}")
        except Exception as e:
            print(f"❌ Error dropping table {table}: {e}")
    
    conn.commit()
    conn.close()
    

def get_patient_id():
    conn = connect_db()
    cursor = conn.cursor()
    
    print("\n-- Retrieve Patient ID --")
    name = input("Enter your full name: ")
    contact = input("Enter your contact number: ")
    
    cursor.execute('''SELECT Patient_ID FROM Patient 
                   WHERE Name = %s AND Contact = %s''', (name, contact))
    result = cursor.fetchone()
    print(f"\nYour Patient ID: {result[0]}") if result else print("\nPatient not found!")
    conn.close()

def view_patient_doctor():
    conn = connect_db()
    cursor = conn.cursor()
    
    patient_id = input("\nEnter Patient ID: ")
    cursor.execute('''SELECT d.Doctor_ID, d.Name, d.Specialization, d.Contact 
                   FROM Patient p
                   JOIN Doctor d ON p.Doctor_ID = d.Doctor_ID
                   WHERE p.Patient_ID = %s''', (patient_id,))
    
    doctors = cursor.fetchall()
    if doctors:
        print("\nYour Doctors:")
        for doc in doctors:
            print(f"ID: {doc[0]} | Name: {doc[1]} | Specialty: {doc[2]} | Contact: {doc[3]}")
    else:
        print("\nNo doctors allocated!")
    conn.close()

def view_patient_room():
    conn = connect_db()
    cursor = conn.cursor()
    
    patient_id = input("\nEnter Patient ID: ")
    cursor.execute('''SELECT Room_Number, Admission_Date 
                   FROM Room_Allocation WHERE Patient_ID = %s''', (patient_id,))
    
    room = cursor.fetchone()
    if room:
        print(f"\nRoom: {room[0]} | Admission Date: {room[1]}")
    else:
        print("\nNo room allocated!")
    conn.close()

def patient_discharge():
    conn = connect_db()
    cursor = conn.cursor()
    
    patient_id = input("Enter Patient ID: ")

    # Validate patient exists
    cursor.execute('''SELECT * FROM Patient WHERE Patient_ID = %s''', (patient_id,))
    if not cursor.fetchone():
        print("\nError: Invalid Patient ID!")
        conn.close()
        return

    # Check doctor assignment
    cursor.execute('''SELECT Doctor_ID FROM Patient WHERE Patient_ID = %s''', (patient_id,))
    doctor_result = cursor.fetchone()
    has_doctor = doctor_result and doctor_result[0] is not None

    # Check room allocation
    cursor.execute('''SELECT Admission_Date FROM Room_Allocation 
                   WHERE Patient_ID = %s AND Discharge_Date IS NULL''', (patient_id,))
    room_result = cursor.fetchone()

    room_charge = 0
    doctor_fee = 0
    discharge_date = None
    days_stayed = 0

    # Room handling
    if room_result:
        cursor.execute('''UPDATE Room_Allocation 
                        SET Discharge_Date = %s 
                        WHERE Patient_ID = %s 
                        AND Discharge_Date IS NULL''',  # Ensure only active room is discharged
                        (discharge_date, patient_id))
        admission_date = room_result[0]
        while True:
            try:
                discharge_date = input("Enter discharge date (YYYY-MM-DD): ")
                admission = datetime.strptime(str(admission_date), "%Y-%m-%d")
                discharge = datetime.strptime(discharge_date, "%Y-%m-%d")
                
                if discharge < admission:
                    print("Error: Discharge date cannot be before admission!")
                    continue
                    
                days_stayed = (discharge - admission).days + 1
                room_charge = days_stayed * 500  # Fixed ₹500 per day
                break
            except ValueError:
                print("Invalid date format! Use YYYY-MM-DD")

    # Doctor handling
    if has_doctor:
        cursor.execute('''SELECT Fee FROM Doctor WHERE Doctor_ID = %s''', (doctor_result[0],))
        doctor_fee = cursor.fetchone()[0]
    else:
        confirm = input("\nWARNING: No doctor assigned! Discharge without treatment? (yes/no): ").lower()
        if confirm != 'yes':
            print("Discharge cancelled!")
            conn.close()
            return

    total = room_charge + doctor_fee

    # Show bill FIRST
    print("\n=== BILL SUMMARY ===")
    if room_result:
        print(f"Room Charges ({days_stayed} days × ₹500): ₹{room_charge}")
    if has_doctor:
        print(f"Doctor Fees: ₹{doctor_fee}")
    print(f"Total Amount: ₹{total}")

    # Payment handling AFTER showing bill
    payment_status = 'Paid'
    payment_message = ""
    
    if total > 0:
        payment = input("\nHas the payment been made? (yes/no): ").lower()
        payment_status = 'Paid' if payment == 'yes' else 'Pending'
        if payment_status == 'Pending':
            payment_message = "\nNOTE: Please clear dues at billing counter within 3 days!"
    else:
        payment_status = 'Free'
        payment_message = "\nNo charges applicable - free discharge!"

    # Update records
    cursor.execute('''INSERT INTO Billing 
                   (Patient_ID, Room_Charges, Doctor_Fees, Total_Amount, Payment_Status)
                   VALUES (%s, %s, %s, %s, %s)''', 
                   (patient_id, room_charge, doctor_fee, total, payment_status))

    if room_result:
        cursor.execute('''UPDATE Room_Allocation 
                       SET Discharge_Date = %s 
                       WHERE Patient_ID = %s''', (discharge_date, patient_id))

    conn.commit()
    print(f"\n✅ Discharge successful! {payment_message}")
    conn.close()
# ==================== DOCTOR FUNCTIONS ====================
def register_doctor():
    conn = connect_db()
    cursor = conn.cursor()
    
    # Automatically generate Doctor ID (D1, D2, etc.)
    doctor_id = generate_doctor_id()
    
    # Collect doctor details
    details = [
        doctor_id,  # Add generated ID
        input("Full Name: ").strip(),
        input("Specialization: ").strip().lower(),
        float(input("Consultation Fee: ")),
        input("Contact (10 digits): ").strip(),
        input("Department: ").strip(),
        input("Qualification: ").strip(),
        input("Date of Joining (YYYY-MM-DD): ").strip(),
        int(input("Years of Experience: "))
    ]
    
    # Insert doctor into database
    cursor.execute('''INSERT INTO Doctor 
        (Doctor_ID, Name, Specialization, Fee, Contact, Department, 
         Qualification, Date_of_Joining, Experience)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)''', details)
    
    # Auto-assign up to 3 patients with matching conditions
    specialization = details[2]  # Specialization is at index 2
    cursor.execute('''UPDATE Patient 
                   SET Doctor_ID = %s 
                   WHERE LOWER(Disease) = %s 
                   AND Doctor_ID IS NULL
                   LIMIT 3''', (doctor_id, specialization))
    
    conn.commit()
    print(f"\nDoctor registered! ID: {doctor_id}")
    print(f"Auto-assigned to {cursor.rowcount} patients.")
    conn.close()

def view_removed_doctors():
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            Doctor_ID, 
            Name, 
            Specialization, 
            Removal_Date 
        FROM Removed_Doctors
        ORDER BY Removal_Date DESC
    ''')
    
    removed_doctors = cursor.fetchall()
    
    if removed_doctors:
        print("\n=== Removed Doctors ===")
        print("ID | Name | Specialization | Removal Date")
        print("-" * 50)
        for doc in removed_doctors:
            print(f"{doc[0]} | {doc[1]} | {doc[2]} | {doc[3]}")
    else:
        print("\nNo removed doctors found!")
    
    conn.close()


def view_removed_patients():
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            Patient_ID, 
            Name, 
            Disease, 
            Removal_Date 
        FROM Removed_Patients
        ORDER BY Removal_Date DESC
    ''')
    
    removed_patients = cursor.fetchall()
    
    if removed_patients:
        print("\n=== Removed Patients ===")
        print("ID | Name | Disease | Removal Date")
        print("-" * 50)
        for p in removed_patients:
            print(f"{p[0]} | {p[1]} | {p[2]} | {p[3]}")
    else:
        print("\nNo removed patients found!")
    
    conn.close()
    

def get_doctor_id():
    conn = connect_db()
    cursor = conn.cursor()
    
    print("\n-- Retrieve Doctor ID --")
    name = input("Enter your full name: ")
    contact = input("Enter your contact number: ")
    
    cursor.execute('''SELECT Doctor_ID FROM Doctor 
                   WHERE Name = %s AND Contact = %s''', (name, contact))
    result = cursor.fetchone()
    print(f"\nYour Doctor ID: {result[0]}") if result else print("\nDoctor not found!")
    conn.close()

def view_doctor_patients():
    conn = connect_db()
    cursor = conn.cursor()
    
    doctor_id = input("\nEnter Doctor ID: ")
    cursor.execute('''SELECT Patient_ID, Name, Age, Gender 
                   FROM Patient 
                   WHERE Doctor_ID = %s''', (doctor_id,))
    
    patients = cursor.fetchall()
    if patients:
        print("\nYour Patients:")
        for pat in patients:
            print(f"ID: {pat[0]} | Name: {pat[1]} | Age: {pat[2]} | Gender: {pat[3]}")
    else:
        print("\nNo patients allocated!")
    conn.close()

# ==================== ADMIN FUNCTIONS ====================
def view_all_patients():
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            p.Patient_ID, p.Name, p.Age, p.Gender, p.Contact, 
            p.Blood_Type, p.Disease,
            d.Name AS Doctor_Name, d.Specialization AS Doctor_Specialization,
            ra.Room_Number, ra.Admission_Date, ra.Discharge_Date,
            CASE 
                WHEN ra.Discharge_Date IS NULL THEN 'In Hospital'
                ELSE 'Discharged'
            END AS Status
        FROM Patient p
        LEFT JOIN Doctor d ON p.Doctor_ID = d.Doctor_ID
        LEFT JOIN Room_Allocation ra ON p.Patient_ID = ra.Patient_ID
        ORDER BY CAST(SUBSTRING(p.Patient_ID, 2) AS UNSIGNED)  -- Numerical sorting
    ''')
    # ... rest of the code ...
    
    patients = cursor.fetchall()
    
    if patients:
        print("\n=== All Patients ===")
        print("ID | Name | Age | Gender | Contact | Blood Type | Disease | Doctor | Specialization | Room | Admission Date | Discharge Date | Status")
        print("-" * 120)
        for p in patients:
            print(f"{p[0]} | {p[1]} | {p[2]} | {p[3]} | {p[4]} | {p[5]} | {p[6]} | {p[7] or 'Not Assigned'} | {p[8] or 'N/A'} | {p[9] or 'N/A'} | {p[10] or 'N/A'} | {p[11] or 'N/A'} | {p[12]}")
    else:
        print("\nNo patients found!")
    
    conn.close()

def view_all_doctors():
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            d.Doctor_ID, d.Name, d.Specialization, d.Fee, d.Contact, 
            d.Department, d.Qualification, d.Date_of_Joining, d.Experience,
            COUNT(p.Patient_ID) AS Patient_Count
        FROM Doctor d
        LEFT JOIN Patient p ON d.Doctor_ID = p.Doctor_ID
        GROUP BY d.Doctor_ID
        ORDER BY CAST(SUBSTRING(d.Doctor_ID, 2) AS UNSIGNED)  -- Numerical sorting
    ''')
    
    doctors = cursor.fetchall()
    
    if doctors:
        print("\n=== All Doctors ===")
        print("ID | Name | Specialization | Fee | Contact | Department | Qualification | Date of Joining | Experience | Patients Assigned")
        print("-" * 120)
        for d in doctors:
            print(f"{d[0]} | {d[1]} | {d[2]} | ₹{d[3]} | {d[4]} | {d[5]} | {d[6]} | {d[7]} | {d[8]} years | {d[9]}")
    else:
        print("\nNo doctors found!")
    
    conn.close()

def view_allocated_rooms():
    conn = connect_db()
    cursor = conn.cursor()
    
    # ========== UPDATED CODE: SHOW STATUS BASED ON DISCHARGE DATE ==========
    cursor.execute('''SELECT 
        Room_Number, 
        Patient_ID, 
        Admission_Date, 
        Discharge_Date,
        CASE 
            WHEN Discharge_Date IS NULL THEN 'Occupied' 
            ELSE 'Vacant' 
        END AS Status
        FROM Room_Allocation''')
    # =======================================================================
    
    print("\nRoom Allocations:")
    for r in cursor.fetchall():
        print(f"Room {r[0]} | Patient {r[1]} | {r[4]} | Admission: {r[2]}")
    
    conn.close()

def view_available_doctors():
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            d.Doctor_ID, 
            d.Name, 
            d.Specialization,
            3 - COUNT(p.Patient_ID) AS Available_Slots
        FROM Doctor d
        LEFT JOIN Patient p ON d.Doctor_ID = p.Doctor_ID
        GROUP BY d.Doctor_ID
        HAVING Available_Slots > 0
        ORDER BY CAST(SUBSTRING(d.Doctor_ID, 2) AS UNSIGNED)
    ''')
    
    available_doctors = cursor.fetchall()
    
    if available_doctors:
        print("\n=== Available Doctors ===")
        print("ID | Name | Specialization | Available Slots")
        print("-" * 50)
        for doc in available_doctors:
            print(f"{doc[0]} | {doc[1]} | {doc[2]} | {doc[3]}")
    else:
        print("\nNo available doctors found!")
    
    conn.close()

def add_sample_data():
    """
    Load a large, realistic synthetic dataset for academic demonstration.

    Important:
    - Demo records use IDs D101-D160 and P10001-P20000.
    - The function intentionally resets the database records before loading the
      synthetic dataset, so old P1-P50/D1-D25 and other demo rows are removed.
    - Re-running the function creates a fresh, clean 10,000-patient dataset.
    - Database tables and PL/SQL objects are preserved; only records are cleared.
    """
    import random
    from datetime import date, timedelta

    conn = connect_db()
    cursor = conn.cursor()

    random.seed(42)

    # -------------------- CONFIGURATION --------------------
    DEMO_DOCTOR_START = 101
    DEMO_DOCTOR_END = 160
    DEMO_PATIENT_START = 10001
    DEMO_PATIENT_END = 20000

    # Realistic hospital departments and clinical conditions.
    department_profiles = [
        ("General Medicine", "general medicine", 0.18, 780),
        ("Cardiology", "cardiology", 0.11, 1250),
        ("Orthopedics", "orthopedics", 0.09, 1100),
        ("Pediatrics", "pediatrics", 0.08, 850),
        ("Pulmonology", "pulmonology", 0.08, 1050),
        ("Gastroenterology", "gastroenterology", 0.07, 1050),
        ("Neurology", "neurology", 0.06, 1200),
        ("Oncology", "oncology", 0.06, 1450),
        ("Nephrology", "nephrology", 0.05, 1150),
        ("Endocrinology", "endocrinology", 0.05, 950),
        ("Gynecology", "gynecology", 0.05, 1000),
        ("Urology", "urology", 0.04, 1050),
        ("Dermatology", "dermatology", 0.03, 850),
        ("ENT", "ent", 0.03, 850),
        ("Psychiatry", "psychiatry", 0.02, 900),
        ("Geriatrics", "geriatrics", 0.02, 900),
    ]

    conditions = [
        ("Hypertension", "Cardiology", "cardiology", 0.090, (45, 82), 5, 10),
        ("Diabetes Mellitus", "Endocrinology", "endocrinology", 0.085, (35, 78), 4, 9),
        ("Ischemic Heart Disease", "Cardiology", "cardiology", 0.060, (48, 84), 6, 14),
        ("Pneumonia", "Pulmonology", "pulmonology", 0.065, (18, 82), 5, 12),
        ("Asthma", "Pulmonology", "pulmonology", 0.045, (8, 60), 3, 7),
        ("COPD", "Pulmonology", "pulmonology", 0.035, (50, 84), 5, 11),
        ("Fracture", "Orthopedics", "orthopedics", 0.060, (18, 78), 4, 14),
        ("Arthritis", "Orthopedics", "orthopedics", 0.045, (45, 82), 3, 8),
        ("Gastritis", "Gastroenterology", "gastroenterology", 0.050, (18, 72), 2, 6),
        ("Gallstones", "Gastroenterology", "gastroenterology", 0.025, (25, 70), 3, 8),
        ("Migraine", "Neurology", "neurology", 0.035, (15, 65), 2, 5),
        ("Stroke", "Neurology", "neurology", 0.025, (50, 88), 8, 18),
        ("Chronic Kidney Disease", "Nephrology", "nephrology", 0.040, (40, 85), 6, 16),
        ("Urinary Tract Infection", "Urology", "urology", 0.040, (18, 78), 2, 6),
        ("Breast Cancer", "Oncology", "oncology", 0.030, (35, 78), 8, 20),
        ("Lung Cancer", "Oncology", "oncology", 0.018, (45, 82), 9, 22),
        ("Thyroid Disorder", "Endocrinology", "endocrinology", 0.030, (20, 70), 2, 6),
        ("Dermatitis", "Dermatology", "dermatology", 0.035, (5, 65), 1, 3),
        ("ENT Infection", "ENT", "ent", 0.035, (5, 70), 1, 4),
        ("Depression & Anxiety", "Psychiatry", "psychiatry", 0.025, (18, 70), 2, 6),
        ("Geriatric Frailty", "Geriatrics", "geriatrics", 0.020, (65, 90), 5, 12),
        ("Viral Fever", "General Medicine", "general medicine", 0.065, (5, 75), 2, 5),
        ("Gastroenteritis", "General Medicine", "general medicine", 0.040, (5, 70), 2, 5),
        ("Anemia", "General Medicine", "general medicine", 0.030, (10, 75), 2, 6),
    ]

    # Normalize condition weights.
    total_condition_weight = sum(x[3] for x in conditions)
    condition_weights = [x[3] / total_condition_weight for x in conditions]

    # Indian-style sample names, cities and insurers.
    first_names = [
        "Aarav", "Aditi", "Arjun", "Ananya", "Kabir", "Ishita", "Rohan",
        "Meera", "Vihaan", "Nisha", "Aditya", "Kavya", "Rahul", "Simran",
        "Karan", "Priya", "Dev", "Sneha", "Manav", "Tanya", "Yash", "Riya",
        "Harsh", "Neha", "Mohit", "Pooja", "Ankit", "Sakshi", "Varun",
        "Shreya", "Abhinav", "Muskan", "Ayush", "Isha", "Dhruv", "Ritika",
        "Sahil", "Komal", "Naveen", "Palak", "Vivek", "Sonia", "Aman",
        "Jasleen", "Gurpreet", "Navya", "Kunal", "Divya", "Mandeep"
    ]
    last_names = [
        "Sharma", "Kaur", "Singh", "Gupta", "Verma", "Kapoor", "Mehta",
        "Malhotra", "Bansal", "Arora", "Sethi", "Chopra", "Khanna",
        "Joshi", "Saxena", "Ahuja", "Gill", "Chawla", "Tiwari", "Reddy"
    ]
    cities = [
        "Patiala", "Chandigarh", "Ludhiana", "Amritsar", "Jalandhar",
        "Bathinda", "Mohali", "Delhi", "Ambala", "Rajpura", "Sangrur",
        "Moga", "Faridkot", "Hoshiarpur", "Karnal"
    ]
    insurers = [
        ("Star Health", 0.20), ("ICICI Lombard", 0.16),
        ("HDFC ERGO", 0.14), ("Bajaj Allianz", 0.12),
        ("Care Health", 0.11), ("Niva Bupa", 0.10),
        ("Government Scheme", 0.08), ("Self Pay", 0.09)
    ]
    insurer_names = [x[0] for x in insurers]
    insurer_weights = [x[1] for x in insurers]

    # -------------------- RESET THE DEMONSTRATION DATABASE --------------------
    # Start from a clean database state so legacy P1-P50/D1-D25 records and
    # manually entered demo rows cannot contaminate the analytics. Tables are
    # cleared in foreign-key-safe order; tables and PL/SQL objects are kept.
    print("\nResetting hospital demonstration data...")

    for table in ["Billing", "Room_Allocation", "Patient", "Doctor",
                  "Removed_Patients", "Removed_Doctors"]:
        try:
            cursor.execute(f"DELETE FROM {table}")
        except Exception as e:
            print(f"Warning: could not clear {table}: {e}")

    # Clear existing emergency records when those PL/SQL tables are present.
    # Errors are ignored because some installations create these tables using
    # a separate SQL script. No emergency table is dropped.
    emergency_tables = [
        "Emergency_Billing", "Emergency_Alert", "Emergency_Assignment",
        "Emergency_Discharge", "Emergency_Patient", "Emergency_Room",
        "Emergency_Doctor"
    ]
    for table in emergency_tables:
        try:
            cursor.execute(f"DELETE FROM {table}")
        except Exception:
            pass

    conn.commit()
    print("Existing hospital records cleared successfully.")

    # -------------------- DOCTORS: 60 --------------------
    doctors = []
    department_to_doctors = {}
    doctor_counter = DEMO_DOCTOR_START

    qualifications = ["MBBS, MD", "MBBS, MS", "MBBS, DNB", "MBBS, DM"]
    doctor_first = [
        "Rajesh", "Priya", "Anil", "Sunita", "Vikram", "Meera", "Karan",
        "Sneha", "Mohan", "Ritu", "Arjun", "Bhavna", "Rahul", "Tanya",
        "Manish", "Nidhi", "Saurabh", "Aisha", "Neeraj", "Shruti",
        "Pankaj", "Anuradha", "Kiran", "Ravi", "Alka", "Sanjay",
        "Kavita", "Rakesh", "Pallavi", "Amit", "Deepak", "Shalini",
        "Vivek", "Monika", "Naveen", "Radhika", "Ashok", "Poonam",
        "Harpreet", "Gaurav", "Rohit", "Swati", "Vikas", "Jyoti",
        "Nitin", "Preeti", "Manoj", "Rachna", "Sumit", "Divya",
        "Suresh", "Neha", "Tarun", "Komal", "Varun", "Isha",
        "Abhishek", "Sonia", "Aman", "Shreya"
    ]

    # Exactly 60 doctors, distributed according to hospital department size.
    doctor_counts = [11, 7, 5, 5, 5, 4, 4, 4, 3, 3, 3, 2, 1, 1, 1, 1]
    for profile_index, (dept, specialization, share, fee) in enumerate(department_profiles):
        doctor_count = doctor_counts[profile_index]
        department_to_doctors[dept] = []
        for _ in range(doctor_count):
            doctor_id = f"D{doctor_counter}"
            doctor_counter += 1
            name = f"Dr. {doctor_first[len(doctors) % len(doctor_first)]} {random.choice(last_names)}"
            experience = random.randint(5, 22)
            joining_year = max(2005, 2026 - experience - random.randint(0, 3))
            joining_month = random.randint(1, 12)
            joining_day = random.randint(1, 26)
            qualification = random.choice(qualifications)
            doctor_fee = fee + random.choice([-50, 0, 50, 100, 150])
            contact = f"98{70000000 + len(doctors):08d}"[-10:]
            doctors.append((
                doctor_id, name, specialization, doctor_fee, contact,
                dept, qualification,
                f"{joining_year}-{joining_month:02d}-{joining_day:02d}",
                experience
            ))
            department_to_doctors[dept].append((doctor_id, doctor_fee))

    cursor.executemany("""
        INSERT INTO Doctor
        (Doctor_ID, Name, Specialization, Fee, Contact, Department,
         Qualification, Date_of_Joining, Experience)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, doctors)

    # -------------------- PATIENT COUNTS: EXACTLY 10,000 --------------------
    # A believable upward trend, with 2026 intentionally representing only
    # January-September rather than a complete year.
    year_counts = {
        2021: 1100,
        2022: 1400,
        2023: 1700,
        2024: 2000,
        2025: 2300,
        2026: 1500
    }

    # Month weights: winter and monsoon create visible but not exaggerated
    # seasonal variation. 2026 is restricted to Jan-Sep.
    month_weights = {
        1: 1.05, 2: 0.90, 3: 0.92, 4: 0.96, 5: 0.98, 6: 1.04,
        7: 1.12, 8: 1.18, 9: 1.13, 10: 1.08, 11: 1.02, 12: 1.12
    }

    # Year-specific small growth/variation keeps the line from looking
    # perfectly artificial.
    patients = []
    room_records = []
    billing_records = []

    patient_number = DEMO_PATIENT_START

    # Current census will be generated separately so it remains around
    # hospital capacity instead of scaling to the 10,000 historical records.
    current_patient_ids = []

    for year, count in year_counts.items():
        months = list(range(1, 10)) if year == 2026 else list(range(1, 13))
        weights = [month_weights[m] for m in months]
        month_choices = random.choices(months, weights=weights, k=count)

        # Add a small disease-pattern change by year so disease trend charts
        # have actual movement instead of flat parallel lines.
        for local_idx in range(count):
            pid = f"P{patient_number}"
            patient_number += 1

            month = month_choices[local_idx]
            last_day = 28
            admission_day = random.randint(1, last_day)
            admission_date = date(year, month, admission_day)

            # Disease selection with gradual epidemiological shifts.
            adjusted = []
            for cond in conditions:
                base = cond[3]
                name = cond[0]
                multiplier = 1.0

                if year >= 2024 and name in ("Diabetes Mellitus", "Hypertension"):
                    multiplier = 1.15
                if year >= 2023 and name in ("Pneumonia", "COPD"):
                    multiplier = 1.08
                if year >= 2025 and name in ("Chronic Kidney Disease", "Ischemic Heart Disease"):
                    multiplier = 1.10
                if year == 2021 and name in ("Viral Fever", "Pneumonia"):
                    multiplier = 1.20
                if month in (7, 8, 9) and name in ("Pneumonia", "Asthma", "Viral Fever", "ENT Infection"):
                    multiplier *= 1.15
                if month in (11, 12, 1) and name in ("Hypertension", "Ischemic Heart Disease", "COPD"):
                    multiplier *= 1.12

                adjusted.append(base * multiplier)

            disease = random.choices(
                [c[0] for c in conditions],
                weights=adjusted,
                k=1
            )[0]
            cond = next(c for c in conditions if c[0] == disease)

            department = cond[1]
            specialization = cond[2]
            age_low, age_high = cond[4]
            age = random.randint(age_low, age_high)

            # Children/young adults have a more realistic gender mix.
            if department == "Gynecology":
                gender = "Female"
            elif department == "Urology":
                gender = random.choices(["Male", "Female"], weights=[65, 35])[0]
            elif department == "Orthopedics":
                gender = random.choices(["Male", "Female"], weights=[58, 42])[0]
            else:
                gender = random.choices(["Male", "Female"], weights=[52, 48])[0]

            name = f"{random.choice(first_names)} {random.choice(last_names)}"
            address = f"{random.randint(10,999)} {random.choice(cities)}"
            contact = f"{random.randint(7000000000,9999999999)}"
            emergency_contact = f"{random.randint(7000000000,9999999999)}"
            blood = random.choices(
                ["O+", "A+", "B+", "AB+", "O-", "A-", "B-", "AB-"],
                weights=[36, 25, 25, 8, 2, 2, 1.5, 0.5]
            )[0]
            insurance = random.choices(insurer_names, weights=insurer_weights, k=1)[0]

            # Workload is intentionally uneven: senior/first doctors in each
            # department receive slightly more patients.
            doc_pool = department_to_doctors.get(department, [])
            if not doc_pool:
                doc_pool = department_to_doctors["General Medicine"]
            doc_weights = [1.45 if i == 0 else 1.20 if i == 1 else 1.0 for i in range(len(doc_pool))]
            doctor_id, doctor_fee = random.choices(doc_pool, weights=doc_weights, k=1)[0]

            patients.append((
                pid, name, age, gender, address, contact, blood,
                emergency_contact, insurance, disease, doctor_id
            ))

            min_stay, max_stay = cond[5], cond[6]
            stay_days = random.randint(min_stay, max_stay)

            # Keep historical dates valid. A patient admitted late in 2026
            # can still be represented as a current patient if selected below.
            discharge_date = admission_date + timedelta(days=stay_days)

            patients_for_current_pool = True
            # Most records are historical/discharged.
            # Exactly 45 patients will be converted to current census later.
            room_number = random.randint(1, 10)

            room_records.append((
                room_number, pid, admission_date,
                discharge_date
            ))

            room_charge = stay_days * 500
            # Doctor fee is the consultation component; complex conditions
            # carry a modest multiplier to create realistic bill variation.
            complexity = 1.0
            if department in ("Oncology", "Cardiology", "Neurology", "Nephrology"):
                complexity = random.uniform(1.15, 1.55)
            doctor_component = round(doctor_fee * complexity, 2)
            total = round(room_charge + doctor_component, 2)

            # Payment behavior: most bills paid, a realistic minority pending.
            payment_status = random.choices(
                ["Paid", "Pending"],
                weights=[91, 9],
                k=1
            )[0]

            billing_records.append((
                pid, room_charge, doctor_component, total, payment_status
            ))

    # -------------------- CREATE CURRENT CENSUS: 45 / 50 --------------------
    # Select recent demo patients from 2026 and convert their room allocation
    # to active admissions. This produces a believable occupancy snapshot.
    recent_ids = [
        p[0] for p in patients
        if p[0] >= "P18500"
    ]
    current_patient_ids = random.sample(recent_ids, 45)

    # Replace their room records with active allocations and remove their bills.
    current_set = set(current_patient_ids)
    room_records = [
        r for r in room_records if r[1] not in current_set
    ]
    billing_records = [
        b for b in billing_records if b[0] not in current_set
    ]

    # Deliberately uneven 45-bed census across the 10 rooms.
    room_occupancies = [5, 4, 5, 4, 5, 4, 5, 4, 5, 4]
    idx = 0
    patient_by_id = {p[0]: p for p in patients}
    for room_no, occupancy in enumerate(room_occupancies, start=1):
        for _ in range(occupancy):
            pid = current_patient_ids[idx]
            idx += 1
            # Current admissions occur in the last 1-18 days.
            admission_date = date(2026, 9, random.randint(1, 18))
            room_records.append((room_no, pid, admission_date, None))

    # -------------------- INSERT PATIENTS / ROOMS / BILLING --------------------
    cursor.executemany("""
        INSERT INTO Patient
        (Patient_ID, Name, Age, Gender, Address, Contact, Blood_Type,
         Emergency_Contact, Insurance_Details, Disease, Doctor_ID)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, patients)

    cursor.executemany("""
        INSERT INTO Room_Allocation
        (Room_Number, Patient_ID, Admission_Date, Discharge_Date)
        VALUES (%s,%s,%s,%s)
    """, room_records)

    cursor.executemany("""
        INSERT INTO Billing
        (Patient_ID, Room_Charges, Doctor_Fees, Total_Amount, Payment_Status)
        VALUES (%s,%s,%s,%s,%s)
    """, billing_records)

    conn.commit()
    conn.close()

    print("\n" + "=" * 72)
    print("REALISTIC HOSPITAL DEMO DATA LOADED")
    print("=" * 72)
    print(f"Doctors created          : {len(doctors)}")
    print(f"Patients created         : {len(patients):,}")
    print(f"Room records created     : {len(room_records):,}")
    print(f"Billing records created  : {len(billing_records):,}")
    print(f"Current hospital census  : {len(current_patient_ids)} / 50 beds")
    print("Historical period        : 2021 - September 2026")
    print("Data type                : Synthetic academic demonstration data")
    print("=" * 72)


def view_unallocated_patients():
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            p.Patient_ID, 
            p.Name, 
            p.Disease,
            p.Contact
        FROM Patient p
        WHERE p.Doctor_ID IS NULL
        ORDER BY CAST(SUBSTRING(p.Patient_ID, 2) AS UNSIGNED)
    ''')
    
    unallocated_patients = cursor.fetchall()
    
    if unallocated_patients:
        print("\n=== Unallocated Patients ===")
        print("ID | Name | Disease | Contact")
        print("-" * 50)
        for p in unallocated_patients:
            print(f"{p[0]} | {p[1]} | {p[2]} | {p[3]}")
    else:
        print("\nAll patients are allocated to doctors!")
    
    conn.close()
def view_current_patients():
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            p.Patient_ID, p.Name, p.Age, p.Gender, p.Contact, 
            p.Blood_Type, p.Disease,
            d.Name AS Doctor_Name, d.Specialization AS Doctor_Specialization,
            ra.Room_Number, ra.Admission_Date
        FROM Patient p
        LEFT JOIN Doctor d ON p.Doctor_ID = d.Doctor_ID
        LEFT JOIN Room_Allocation ra ON p.Patient_ID = ra.Patient_ID
        WHERE ra.Discharge_Date IS NULL
        ORDER BY CAST(SUBSTRING(p.Patient_ID, 2) AS UNSIGNED)  -- Numerical sorting
    ''')
    # ... rest of the code ...
    
    current_patients = cursor.fetchall()
    
    if current_patients:
        print("\n=== Current Patients (In Hospital) ===")
        print("ID | Name | Age | Gender | Contact | Blood Type | Disease | Doctor | Specialization | Room | Admission Date")
        print("-" * 120)
        for p in current_patients:
            print(f"{p[0]} | {p[1]} | {p[2]} | {p[3]} | {p[4]} | {p[5]} | {p[6]} | {p[7] or 'Not Assigned'} | {p[8] or 'N/A'} | {p[9] or 'N/A'} | {p[10] or 'N/A'}")
    else:
        print("\nNo current patients found!")
    
    conn.close()

def view_discharged_patients():
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            p.Patient_ID, p.Name, p.Age, p.Gender, p.Contact, 
            p.Blood_Type, p.Disease,
            d.Name AS Doctor_Name, d.Specialization AS Doctor_Specialization,
            ra.Room_Number, ra.Admission_Date, ra.Discharge_Date,
            b.Total_Amount, b.Payment_Status
        FROM Patient p
        LEFT JOIN Doctor d ON p.Doctor_ID = d.Doctor_ID
        LEFT JOIN Room_Allocation ra ON p.Patient_ID = ra.Patient_ID
        LEFT JOIN Billing b ON p.Patient_ID = b.Patient_ID
        WHERE ra.Discharge_Date IS NOT NULL
        ORDER BY CAST(SUBSTRING(p.Patient_ID, 2) AS UNSIGNED)  -- Numerical sorting
    ''')
    # ... rest of the code ...
    
    discharged_patients = cursor.fetchall()
    
    if discharged_patients:
        print("\n=== Discharged Patients ===")
        print("ID | Name | Age | Gender | Contact | Blood Type | Disease | Doctor | Specialization | Room | Admission Date | Discharge Date | Total Amount | Payment Status")
        print("-" * 150)
        for p in discharged_patients:
            print(f"{p[0]} | {p[1]} | {p[2]} | {p[3]} | {p[4]} | {p[5]} | {p[6]} | {p[7] or 'Not Assigned'} | {p[8] or 'N/A'} | {p[9] or 'N/A'} | {p[10] or 'N/A'} | {p[11] or 'N/A'} | ₹{p[12]} | {p[13]}")
    else:
        print("\nNo discharged patients found!")
    
    conn.close()
    

# ==================== ROOM ALLOCATION LOGIC ====================
def allocate_room_to_patient():
    conn = connect_db()
    cursor = conn.cursor()
    
    patient_id = input("Enter Patient ID to allocate room: ")
    
    # ========== NEW CODE: CHECK ACTIVE ALLOCATION ==========
    cursor.execute('''SELECT * FROM Room_Allocation 
                   WHERE Patient_ID = %s 
                   AND Discharge_Date IS NULL''', (patient_id,))
    if cursor.fetchone():
        print("\n❌ Error: Patient already has an active room allocation!")
        conn.close()
        return
    
    # Proceed with allocation if no active room
    # ... rest of your existing code ...

    
    # Check existing allocation
    cursor.execute('''SELECT * FROM Room_Allocation 
                   WHERE Patient_ID = %s AND Discharge_Date IS NULL''', (patient_id,))
    if cursor.fetchone():
        print("\nError: Patient already has active room allocation!")
        conn.close()
        return

    # Allocation mode selection
    print("\nChoose allocation mode:")
    print("1. Automatic Allocation")
    print("2. Manual Room Selection")
    mode = input("Enter choice (1/2): ")

    room_number = None
    
    if mode == '1':  # Automatic allocation
        # Find first available room (1-10) with space
        cursor.execute('''
            SELECT Room_Number FROM (
                SELECT Room_Number, COUNT(*) as occupants 
                FROM Room_Allocation 
                WHERE Discharge_Date IS NULL
                AND Room_Number BETWEEN 1 AND 10
                GROUP BY Room_Number
                HAVING occupants < 5
                ORDER BY Room_Number ASC
            ) AS available_rooms 
            UNION 
            SELECT t.Room_Number 
            FROM (
                SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 
                UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
            ) t(Room_Number)
            LEFT JOIN Room_Allocation ra 
            ON t.Room_Number = ra.Room_Number AND ra.Discharge_Date IS NULL
            WHERE ra.Room_Number IS NULL
            ORDER BY Room_Number ASC
            LIMIT 1
        ''')
        result = cursor.fetchone()
        room_number = result[0] if result else None

    elif mode == '2':  # Manual selection
        while True:
            try:
                room_number = int(input("Enter room number (1-10): "))
                if not 1 <= room_number <= 10:
                    print("Invalid room! Must be between 1-10")
                    continue
                
                # Check room capacity
                cursor.execute('''
                    SELECT COUNT(*) FROM Room_Allocation 
                    WHERE Room_Number = %s 
                    AND Discharge_Date IS NULL
                ''', (room_number,))
                count = cursor.fetchone()[0]
                
                if count >= 5:
                    print(f"Room {room_number} is full (5/5 patients)")
                    continue
                    
                break  # Valid room selected
                
            except ValueError:
                print("Invalid input! Enter number between 1-10")

    # Final allocation
    if room_number:
        admission_date = datetime.now().date()
        cursor.execute('''INSERT INTO Room_Allocation 
                       (Room_Number, Patient_ID, Admission_Date)
                       VALUES (%s, %s, %s)''', 
                       (room_number, patient_id, admission_date))
        conn.commit()
        print(f"\nPatient {patient_id} allocated to Room {room_number}")
    else:
        print("\nError: No available rooms!")

    conn.close()



def remove_doctor():
    conn = connect_db()
    cursor = conn.cursor()
    
    doctor_id = input("Enter Doctor ID to remove: ")
    
    # Validate doctor exists
    cursor.execute('SELECT * FROM Doctor WHERE Doctor_ID = %s', (doctor_id,))
    if not cursor.fetchone():
        print("Error: Doctor does not exist!")
        conn.close()
        return
    
    confirm = input(f"Are you sure you want to remove Doctor {doctor_id}? (yes/no): ").lower()
    if confirm != 'yes':
        print("Deletion cancelled!")
        conn.close()
        return
    
    # Archive doctor
    cursor.execute('''
        INSERT INTO Removed_Doctors 
        SELECT *, CURDATE() FROM Doctor 
        WHERE Doctor_ID = %s
    ''', (doctor_id,))
    
    # Unassign patients
    cursor.execute('''
        UPDATE Patient 
        SET Doctor_ID = NULL 
        WHERE Doctor_ID = %s
    ''', (doctor_id,))
    
    # Delete doctor
    cursor.execute('DELETE FROM Doctor WHERE Doctor_ID = %s', (doctor_id,))
    
    conn.commit()
    print(f"Doctor {doctor_id} removed and patients unassigned!")
    conn.close()
    
    
    
def remove_patient():
    conn = connect_db()
    cursor = conn.cursor()
    
    patient_id = input("Enter Patient ID to remove: ")
    
    # Validate patient exists
    cursor.execute('SELECT * FROM Patient WHERE Patient_ID = %s', (patient_id,))
    if not cursor.fetchone():
        print("Error: Patient does not exist!")
        conn.close()
        return
    
    confirm = input(f"Are you sure you want to remove Patient {patient_id}? (yes/no): ").lower()
    if confirm != 'yes':
        print("Deletion cancelled!")
        conn.close()
        return
    
    # Archive patient
    cursor.execute('''
        INSERT INTO Removed_Patients 
        SELECT *, CURDATE() FROM Patient 
        WHERE Patient_ID = %s
    ''', (patient_id,))
    
    # Delete related records
    cursor.execute('DELETE FROM Billing WHERE Patient_ID = %s', (patient_id,))
    cursor.execute('DELETE FROM Room_Allocation WHERE Patient_ID = %s', (patient_id,))
    cursor.execute('DELETE FROM Patient WHERE Patient_ID = %s', (patient_id,))
    
    conn.commit()
    print(f"Patient {patient_id} removed successfully!")
    conn.close()
    
def change_patient_room():
    conn = connect_db()
    cursor = conn.cursor()
    
    patient_id = input("Enter Patient ID to change room: ")
    
    # Verify current allocation
    cursor.execute('''SELECT Room_Number FROM Room_Allocation 
                   WHERE Patient_ID = %s AND Discharge_Date IS NULL''', (patient_id,))
    current_room = cursor.fetchone()
    
    if not current_room:
        print("\nError: Patient has no active room allocation!")
        conn.close()
        return
    
    # Get new room number
    while True:
        try:
            new_room = int(input("Enter new room number (1-10): "))
            if not 1 <= new_room <= 10:
                print("Invalid room! Must be between 1-10")
                continue
                
            # Check new room capacity
            cursor.execute('''
                SELECT COUNT(*) FROM Room_Allocation 
                WHERE Room_Number = %s 
                AND Discharge_Date IS NULL
            ''', (new_room,))
            count = cursor.fetchone()[0]
            
            if count >= 5:
                print(f"Room {new_room} is full (5/5 patients)")
                continue
                
            break  # Valid room
                
        except ValueError:
            print("Invalid input! Enter number between 1-10")

    # Update allocation
    cursor.execute('''
        UPDATE Room_Allocation 
        SET Room_Number = %s 
        WHERE Patient_ID = %s 
        AND Discharge_Date IS NULL
    ''', (new_room, patient_id))
    
    conn.commit()
    print(f"\nPatient {patient_id} moved from Room {current_room[0]} to Room {new_room}")
    conn.close() 


def register_emergency_patient():
    conn = connect_db()
    cursor = conn.cursor()

    name = input("Enter Emergency Patient Name: ")
    condition = input("Enter Condition: ")

    try:
        # STEP 1️⃣: Register patient using your stored procedure
        cursor.execute("CALL RegisterEmergencyPatient(%s, %s)", (name, condition))
        conn.commit()
        print("✅ Patient Registered Successfully!")

        # STEP 2️⃣: Get the latest patient ID
        cursor.execute("SELECT MAX(E_ID) FROM Emergency_Patient")
        patient_id = cursor.fetchone()[0]

        # STEP 3️⃣: Find doctor with least load (who still has capacity)
        cursor.execute("""
            SELECT ED_ID 
            FROM Emergency_Doctor 
            WHERE (SELECT COUNT(*) FROM Emergency_Assignment 
                   WHERE ED_ID = Emergency_Doctor.ED_ID) < Max_Patients
            ORDER BY (SELECT COUNT(*) FROM Emergency_Assignment 
                      WHERE ED_ID = Emergency_Doctor.ED_ID) ASC
            LIMIT 1
        """)
        doctor = cursor.fetchone()

        if doctor:
            doctor_id = doctor[0]
        else:
            doctor_id = None

        # STEP 4️⃣: Find available room
        cursor.execute("""
            SELECT ER_ID FROM Emergency_Room WHERE Status = 'Available' LIMIT 1
        """)
        room = cursor.fetchone()

        if room:
            room_id = room[0]
        else:
            room_id = None

        # STEP 5️⃣: If doctor and room available, assign them
        if doctor_id and room_id:
            cursor.execute("""
                INSERT INTO Emergency_Assignment (E_ID, ED_ID, ER_ID)
                VALUES (%s, %s, %s)
            """, (patient_id, doctor_id, room_id))
            conn.commit()

            # Mark room as occupied
            cursor.execute("""
                UPDATE Emergency_Room SET Status = 'Occupied' WHERE ER_ID = %s
            """, (room_id,))
            conn.commit()

            print(f"Assigned Doctor ID: {doctor_id}")
            print(f"Assigned Room ID: {room_id}")

        else:
            alert_message = "No doctor or room available."
            cursor.execute("""
                INSERT INTO Emergency_Alert (E_ID, Alert_Message)
                VALUES (%s, %s)
            """, (patient_id, alert_message))
            conn.commit()
            print("No doctor or room available. Alert logged.")

        # STEP 6️⃣: Show current queue count
        cursor.execute("SELECT GetEmergencyQueueCount()")
        queue = cursor.fetchone()[0]
        print("Current Emergency Queue Count:", queue)

    except Exception as e:
        print("Error:", e)

    conn.close()




def discharge_emergency_patients():
    conn = connect_db()
    cursor = conn.cursor()

    patient_id = input("Enter Emergency Patient ID to discharge: ")

    # Check if patient exists and not already discharged
    cursor.execute("""
        SELECT COUNT(*) 
        FROM Emergency_Patient 
        WHERE E_ID = %s AND E_ID NOT IN (SELECT E_ID FROM Emergency_Discharge)
    """, (patient_id,))
    exists = cursor.fetchone()[0]

    if exists == 0:
        print("\n❌ Invalid Patient ID or Already Discharged!\n")
    else:
        try:
            cursor.callproc("DischargeEmergencyPatients", (patient_id,))
            conn.commit()
            print("\n✅ Patient Discharged Successfully!\n")
        except Exception as e:
            print("Error:", e)

    conn.close()






def view_emergency_assignments():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM Emergency_Assignment")
    assignments = cursor.fetchall()

    if assignments:
        for row in assignments:
            print("Patient ID:", row[0], "| Doctor ID:", row[1], "| Room ID:", row[2], "| Assigned Time:", row[3])
    else:
        print("No current emergency assignments.")

    conn.close()






def register_emergency_doctor():
    conn = connect_db()
    cursor = conn.cursor()

    name = input("Enter Doctor Name: ")
    specialization = input("Enter Specialization: ")
    shift = input("Enter Shift (Day/Night): ")
    max_patients = int(input("Enter Maximum Patients the Doctor can handle: "))
    fee = int(input("Enter doctor's consultation fee (default 500 if left blank): ") or 500)


    try:
        cursor.execute("CALL AddEmergencyDoctor(%s, %s, %s, %s,%s)", (name, specialization, shift, max_patients,fee))
        conn.commit()
        print("✅ Emergency Doctor Registered Successfully!")
    except Exception as e:
        print("Error:", e)

    conn.close()




def view_emergency_doctors():
    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM Emergency_Doctor")
        doctors = cursor.fetchall()

        if doctors:
            for doc in doctors:
                print(f"Doctor ID: {doc[0]} | Name: {doc[1]} | Specialization: {doc[2]} | Shift: {doc[3]} | Max Patients: {doc[4]} | Fee: ₹{doc[5]}")
        else:
            print("No Emergency Doctors found.")

    except Exception as e:
        print("Error:", e)

    conn.close()


def view_current_emergency_patients():
    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM Emergency_Patient")
        patients = cursor.fetchall()

        if patients:
            for pat in patients:
                print(f"Patient ID: {pat[0]} | Name: {pat[1]} | Condition: {pat[2]} | Entry Time: {pat[3]}")
        else:
            print("No Emergency Patients currently registered.")

    except Exception as e:
        print("Error:", e)

    conn.close()



def view_discharged_emergency_patients():
    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM Emergency_Discharge")
        discharged = cursor.fetchall()

        if discharged:
            for pat in discharged:
                print(f"Patient ID: {pat[0]} | Name: {pat[1]} | Condition: {pat[2]} | Entry Time: {pat[3]} | Discharged At: {pat[4]}")
        else:
            print("No discharged emergency patients found.")

    except Exception as e:
        print("Error:", e)

    conn.close()




def view_room_allocations():
    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM Emergency_Room")
        rooms = cursor.fetchall()

        if rooms:
            for room in rooms:
                print(f"Room ID: {room[0]} | Room Number: {room[1]} | Status: {room[2]}")
        else:
            print("No Emergency Rooms found.")

    except Exception as e:
        print("Error:", e)

    conn.close()


def generate_emergency_billing():
    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("CALL GenerateEmergencyBilling()")
        conn.commit()
        print("\n✅ Billing generated for all active emergency patients.\n")
    except Exception as e:
        print("Error:", e)

    conn.close()



def view_emergency_bills():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM Emergency_Billing ORDER BY Billing_Time DESC")
    bills = cursor.fetchall()

    if bills:
        for bill in bills:
            print(f"\nPatient ID: {bill[0]}\nRoom Charges: ₹{bill[1]}\nDoctor Fees: ₹{bill[2]}\nTotal Amount: ₹{bill[3]}\nTime: {bill[4]}\n")
    else:
        print("No billing records found.")

    conn.close()



def view_emergency_queue_count():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM Emergency_Patient WHERE E_ID NOT IN (SELECT E_ID FROM Emergency_Discharge)")
    count = cursor.fetchone()[0]

    print("\n===============================")
    print(f"📝 Current Emergency Queue Count: {count}")
    print("===============================\n")

    conn.close()



def view_emergency_doctor_load():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ED_ID, COUNT(*) AS Assigned_Patients 
        FROM Emergency_Assignment 
        GROUP BY ED_ID
    """)
    data = cursor.fetchall()

    print("\n===============================")
    print("🚑 Emergency Doctor Load")
    print("===============================\n")

    if data:
        for row in data:
            print(f"Doctor ID: {row[0]}, Assigned Patients: {row[1]}")
            print("---------------------------")
    else:
        print("No doctors have patients assigned.\n")

    conn.close()



# ==================== HOSPITAL ANALYTICS ====================
def analytics_dashboard():
    """
    Professional, Spyder-friendly analytics dashboard.

    Connection handling is deliberately kept simple and defensive because
    Spyder/IPython can retain an old PyMySQL connection between executions.
    The dashboard always starts with a fresh connection and reconnects once
    automatically if MySQL reports a dropped/stale connection.
    """
    DEMO_MIN = 10001
    DEMO_MAX = 20000

    conn = None
    cursor = None

    def open_connection():
        nonlocal conn, cursor
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass
        conn = connect_db()
        cursor = conn.cursor()

    def q(sql, params=()):
        """Execute a query with one automatic reconnect retry."""
        nonlocal conn, cursor
        try:
            if conn is None:
                open_connection()
            cursor.execute(sql, params)
            return cursor.fetchall()
        except (pymysql.err.InterfaceError, pymysql.err.OperationalError):
            open_connection()
            cursor.execute(sql, params)
            return cursor.fetchall()

    open_connection()

    # Check whether the clean analytics dataset already exists.
    demo_count = q("""
        SELECT COUNT(*) FROM Patient
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
    """, (DEMO_MIN, DEMO_MAX))[0][0]

    if demo_count == 0:
        print("\nNo analytics demo dataset found. Loading the 10,000-patient hospital dataset...")
        try:
            conn.close()
        except Exception:
            pass
        conn = None
        cursor = None
        add_sample_data()
        open_connection()

    # -------------------- KPI QUERIES --------------------
    total_patients = q("""
        SELECT COUNT(*) FROM Patient
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
    """, (DEMO_MIN, DEMO_MAX))[0][0]

    total_doctors = q("""
        SELECT COUNT(*) FROM Doctor
        WHERE CAST(SUBSTRING(Doctor_ID,2) AS UNSIGNED) BETWEEN 101 AND 160
    """)[0][0]

    current_census = q("""
        SELECT COUNT(DISTINCT Patient_ID)
        FROM Room_Allocation
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
          AND Discharge_Date IS NULL
    """, (DEMO_MIN, DEMO_MAX))[0][0]

    total_beds = 50
    occupancy = (current_census / total_beds * 100) if total_beds else 0

    billing_kpis = q("""
        SELECT
            COALESCE(SUM(Total_Amount),0),
            COALESCE(SUM(CASE WHEN Payment_Status='Paid' THEN Total_Amount ELSE 0 END),0),
            COALESCE(SUM(CASE WHEN Payment_Status='Pending' THEN Total_Amount ELSE 0 END),0),
            COALESCE(AVG(Total_Amount),0),
            COUNT(*)
        FROM Billing
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
    """, (DEMO_MIN, DEMO_MAX))[0]

    total_revenue, collected_revenue, pending_revenue, avg_bill, bill_count = billing_kpis
    collection_rate = (float(collected_revenue) / float(total_revenue) * 100) if total_revenue else 0

    avg_los = q("""
        SELECT COALESCE(AVG(DATEDIFF(Discharge_Date, Admission_Date)),0)
        FROM Room_Allocation
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
          AND Discharge_Date IS NOT NULL
    """, (DEMO_MIN, DEMO_MAX))[0][0]

    # -------------------- ANALYTIC DATA --------------------
    yearly = q("""
        SELECT YEAR(Admission_Date), COUNT(*)
        FROM Room_Allocation
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY YEAR(Admission_Date)
        ORDER BY YEAR(Admission_Date)
    """, (DEMO_MIN, DEMO_MAX))

    monthly = q("""
        SELECT MONTH(Admission_Date), COUNT(*)
        FROM Room_Allocation
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY MONTH(Admission_Date)
        ORDER BY MONTH(Admission_Date)
    """, (DEMO_MIN, DEMO_MAX))

    monthly_year = q("""
        SELECT YEAR(Admission_Date), MONTH(Admission_Date), COUNT(*)
        FROM Room_Allocation
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY YEAR(Admission_Date), MONTH(Admission_Date)
        ORDER BY YEAR(Admission_Date), MONTH(Admission_Date)
    """, (DEMO_MIN, DEMO_MAX))

    diseases = q("""
        SELECT Disease, COUNT(*) AS Cases
        FROM Patient
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY Disease
        ORDER BY Cases DESC
    """, (DEMO_MIN, DEMO_MAX))

    disease_year = q("""
        SELECT YEAR(ra.Admission_Date), p.Disease, COUNT(*)
        FROM Patient p
        JOIN Room_Allocation ra ON p.Patient_ID=ra.Patient_ID
        WHERE CAST(SUBSTRING(p.Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY YEAR(ra.Admission_Date), p.Disease
        ORDER BY YEAR(ra.Admission_Date), COUNT(*) DESC
    """, (DEMO_MIN, DEMO_MAX))

    departments = q("""
        SELECT d.Department, COUNT(*) AS Patients
        FROM Patient p
        JOIN Doctor d ON p.Doctor_ID=d.Doctor_ID
        WHERE CAST(SUBSTRING(p.Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY d.Department
        ORDER BY Patients DESC
    """, (DEMO_MIN, DEMO_MAX))

    doctor_load = q("""
        SELECT d.Name, d.Department, COUNT(p.Patient_ID) AS Patients
        FROM Doctor d
        LEFT JOIN Patient p ON d.Doctor_ID=p.Doctor_ID
        WHERE CAST(SUBSTRING(d.Doctor_ID,2) AS UNSIGNED) BETWEEN 101 AND 160
        GROUP BY d.Doctor_ID, d.Name, d.Department
        ORDER BY Patients DESC
    """)

    room_current = q("""
        SELECT Room_Number, COUNT(*) AS Occupied
        FROM Room_Allocation
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
          AND Discharge_Date IS NULL
        GROUP BY Room_Number
        ORDER BY Room_Number
    """, (DEMO_MIN, DEMO_MAX))

    room_history = q("""
        SELECT Room_Number, COUNT(*) AS Admissions
        FROM Room_Allocation
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY Room_Number
        ORDER BY Room_Number
    """, (DEMO_MIN, DEMO_MAX))

    revenue_year = q("""
        SELECT YEAR(ra.Admission_Date), COALESCE(SUM(b.Total_Amount),0)
        FROM Billing b
        JOIN Room_Allocation ra ON b.Patient_ID=ra.Patient_ID
        WHERE CAST(SUBSTRING(b.Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY YEAR(ra.Admission_Date)
        ORDER BY YEAR(ra.Admission_Date)
    """, (DEMO_MIN, DEMO_MAX))

    dept_revenue = q("""
        SELECT d.Department, COALESCE(SUM(b.Total_Amount),0)
        FROM Billing b
        JOIN Patient p ON b.Patient_ID=p.Patient_ID
        JOIN Doctor d ON p.Doctor_ID=d.Doctor_ID
        WHERE CAST(SUBSTRING(b.Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY d.Department
        ORDER BY SUM(b.Total_Amount) DESC
    """, (DEMO_MIN, DEMO_MAX))

    dept_los = q("""
        SELECT d.Department,
               ROUND(AVG(DATEDIFF(ra.Discharge_Date,ra.Admission_Date)),1)
        FROM Room_Allocation ra
        JOIN Patient p ON ra.Patient_ID=p.Patient_ID
        JOIN Doctor d ON p.Doctor_ID=d.Doctor_ID
        WHERE CAST(SUBSTRING(p.Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
          AND ra.Discharge_Date IS NOT NULL
        GROUP BY d.Department
        ORDER BY AVG(DATEDIFF(ra.Discharge_Date,ra.Admission_Date)) DESC
    """, (DEMO_MIN, DEMO_MAX))

    payment = q("""
        SELECT Payment_Status, COUNT(*), COALESCE(SUM(Total_Amount),0)
        FROM Billing
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY Payment_Status
    """, (DEMO_MIN, DEMO_MAX))

    gender = q("""
        SELECT Gender, COUNT(*)
        FROM Patient
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY Gender
    """, (DEMO_MIN, DEMO_MAX))

    age_groups = q("""
        SELECT
            CASE
                WHEN Age < 18 THEN '0-17'
                WHEN Age BETWEEN 18 AND 30 THEN '18-30'
                WHEN Age BETWEEN 31 AND 45 THEN '31-45'
                WHEN Age BETWEEN 46 AND 60 THEN '46-60'
                ELSE '61+'
            END AS Age_Group,
            COUNT(*)
        FROM Patient
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        GROUP BY Age_Group
        ORDER BY FIELD(Age_Group,'0-17','18-30','31-45','46-60','61+')
    """, (DEMO_MIN, DEMO_MAX))

    # -------------------- CONSOLE SUMMARY --------------------
    print("\n" + "=" * 92)
    print("                 HOSPITAL ANALYTICS & MANAGEMENT INTELLIGENCE")
    print("=" * 92)
    print(
        f"Patients {total_patients:,} | Doctors {total_doctors} | "
        f"Current Census {current_census}/{total_beds} | Occupancy {occupancy:.1f}%"
    )
    print(
        f"Revenue ₹{float(total_revenue):,.0f} | Collected ₹{float(collected_revenue):,.0f} | "
        f"Pending ₹{float(pending_revenue):,.0f} | Avg Bill ₹{float(avg_bill):,.0f}"
    )
    print(
        f"Collection Rate {collection_rate:.1f}% | "
        f"Average Length of Stay {float(avg_los):.1f} days"
    )
    print("-" * 92)

    if yearly:
        latest_year, latest_count = yearly[-1]
        previous = yearly[-2][1] if len(yearly) > 1 else None
        if previous:
            growth = (latest_count - previous) / previous * 100
            print(f"• Latest admission year: {latest_year} — {latest_count:,} admissions "
                  f"({'+' if growth >= 0 else ''}{growth:.1f}% vs previous year).")

    if diseases:
        print(f"• Leading clinical condition: {diseases[0][0]} — {diseases[0][1]:,} cases.")
    if departments:
        print(f"• Highest patient volume: {departments[0][0]} — {departments[0][1]:,} patients.")
    if dept_revenue:
        print(f"• Highest revenue department: {dept_revenue[0][0]} — ₹{float(dept_revenue[0][1]):,.0f}.")
    if doctor_load:
        print(f"• Highest doctor workload: {doctor_load[0][0]} — {doctor_load[0][2]:,} patients.")
    if monthly:
        peak_month = max(monthly, key=lambda x: x[1])
        month_name = [
            "January","February","March","April","May","June",
            "July","August","September","October","November","December"
        ][peak_month[0]-1]
        print(f"• Peak admission month: {month_name} — {peak_month[1]:,} admissions.")
    print("• Synthetic data is for academic demonstration only.")
    print("=" * 92)

    # -------------------- VISUAL DESIGN --------------------
    plt.close("all")
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 9,
        "figure.facecolor": "#101820",
        "axes.facecolor": "#17232e",
        "axes.edgecolor": "#506070",
        "axes.labelcolor": "#dce6ef",
        "xtick.color": "#c9d5df",
        "ytick.color": "#c9d5df",
        "text.color": "#f2f6f9",
        "grid.color": "#4c5a66",
        "grid.alpha": 0.28
    })

    BLUE = "#4ea1ff"
    CYAN = "#35d0ba"
    ORANGE = "#ffad5a"
    RED = "#ff6b6b"
    PURPLE = "#a78bfa"
    GREEN = "#55d187"
    MUTED = "#91a4b5"
    PANEL = "#17232e"
    BG = "#101820"

    # -------------------- FIGURE 1: EXECUTIVE DASHBOARD --------------------
    fig = plt.figure(figsize=(18, 11), facecolor=BG)
    gs = fig.add_gridspec(
        4, 6, left=0.045, right=0.975, bottom=0.055, top=0.88,
        hspace=0.85, wspace=0.65
    )
    fig.suptitle(
        "HOSPITAL MANAGEMENT SYSTEM  |  EXECUTIVE ANALYTICS",
        fontsize=21, fontweight="bold", color="#ffffff", y=0.95
    )
    fig.text(
        0.5, 0.915,
        "Synthetic demonstration dataset • 10,000 patients • 2021–Sep 2026",
        ha="center", fontsize=10.5, color=MUTED
    )

    kpis = [
        ("PATIENTS", f"{total_patients:,}", BLUE),
        ("CURRENT CENSUS", f"{current_census}/50", CYAN),
        ("BED OCCUPANCY", f"{occupancy:.1f}%", ORANGE),
        ("TOTAL REVENUE", f"₹{float(total_revenue)/100000:.1f}L", GREEN),
        ("COLLECTION RATE", f"{collection_rate:.1f}%", PURPLE),
        ("AVG LENGTH OF STAY", f"{float(avg_los):.1f} d", RED),
    ]
    for i, (label, value, color) in enumerate(kpis):
        ax = fig.add_axes([0.045 + i * 0.155, 0.895, 0.135, 0.075])
        ax.set_facecolor(PANEL)
        for spine in ax.spines.values():
            spine.set_color(color)
            spine.set_linewidth(1.5)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.text(0.06, 0.68, label, fontsize=8, color=MUTED, transform=ax.transAxes)
        ax.text(0.06, 0.25, value, fontsize=17, fontweight="bold",
                color=color, transform=ax.transAxes)

    ax = fig.add_subplot(gs[0:2, 0:3])
    if yearly:
        xs = [str(x[0]) for x in yearly]
        ys = [x[1] for x in yearly]
        ax.plot(xs, ys, marker="o", markersize=7, linewidth=2.8, color=BLUE)
        ax.fill_between(range(len(xs)), ys, alpha=0.12, color=BLUE)
        for i, v in enumerate(ys):
            ax.annotate(f"{v:,}", (i, v), textcoords="offset points",
                        xytext=(0, 8), ha="center", fontsize=8, color="#dce6ef")
    ax.set_title("Admissions Growth Over Time", loc="left")
    ax.set_ylabel("Admissions")
    ax.grid(True, axis="y")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax = fig.add_subplot(gs[0:2, 3:6])
    if monthly:
        labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        vals = [0] * 12
        for mth, count in monthly:
            vals[mth-1] = count
        bars = ax.bar(labels, vals, color=CYAN, alpha=0.88)
        peak = max(range(12), key=lambda i: vals[i])
        bars[peak].set_color(ORANGE)
        ax.annotate(
            f"Peak: {labels[peak]}",
            xy=(peak, vals[peak]), xytext=(peak, vals[peak] * 1.12),
            ha="center", color=ORANGE, fontsize=9, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=ORANGE)
        )
    ax.set_title("Seasonal Admission Pattern", loc="left")
    ax.set_ylabel("Admissions")
    ax.grid(True, axis="y")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax = fig.add_subplot(gs[2:4, 0:2])
    top_d = diseases[:10][::-1]
    if top_d:
        ax.barh([x[0] for x in top_d], [x[1] for x in top_d], color=PURPLE)
    ax.set_title("Top 10 Clinical Conditions", loc="left")
    ax.set_xlabel("Cases")
    ax.grid(True, axis="x")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax = fig.add_subplot(gs[2:4, 2:4])
    top_dep = departments[:10][::-1]
    if top_dep:
        ax.barh([x[0] for x in top_dep], [x[1] for x in top_dep], color=BLUE)
    ax.set_title("Department Patient Volume", loc="left")
    ax.set_xlabel("Patients")
    ax.grid(True, axis="x")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax = fig.add_subplot(gs[2:4, 4])
    if payment:
        vals = [x[1] for x in payment]
        labels = [x[0] for x in payment]
        pie_colors = [GREEN if x.lower() == "paid" else RED for x in labels]
        ax.pie(
            vals, labels=labels, autopct="%1.1f%%", startangle=90,
            colors=pie_colors, pctdistance=0.72,
            wedgeprops=dict(width=0.42, edgecolor=BG)
        )
        ax.text(0, 0, f"{bill_count:,}\nBills", ha="center", va="center",
                fontsize=12, fontweight="bold")
    ax.set_title("Billing Status", pad=12)

    ax = fig.add_subplot(gs[2:4, 5])
    if gender:
        vals = [x[1] for x in gender]
        labels = [x[0] for x in gender]
        ax.pie(
            vals, labels=labels, autopct="%1.1f%%", startangle=90,
            colors=[BLUE, ORANGE], pctdistance=0.72,
            wedgeprops=dict(width=0.42, edgecolor=BG)
        )
        ax.text(0, 0, f"{total_patients:,}\nPatients", ha="center",
                va="center", fontsize=11, fontweight="bold")
    ax.set_title("Patient Gender Mix", pad=12)

    plt.show()

    # -------------------- FIGURE 2: CLINICAL INTELLIGENCE --------------------
    fig2, axes = plt.subplots(2, 2, figsize=(18, 11), facecolor=BG)
    fig2.suptitle("CLINICAL INTELLIGENCE & PATIENT DEMAND", fontsize=20,
                  fontweight="bold", color="#ffffff", y=0.96)

    ax = axes[0, 0]
    trend_names = [x[0] for x in diseases[:6]]
    years = sorted(set(x[0] for x in disease_year))
    trend_map = {name: {y: 0 for y in years} for name in trend_names}
    for y, disease, count in disease_year:
        if disease in trend_map:
            trend_map[disease][y] = count
    line_colors = [BLUE, CYAN, ORANGE, PURPLE, GREEN, RED]
    for color, disease in zip(line_colors, trend_names):
        ax.plot(
            [str(y) for y in years],
            [trend_map[disease][y] for y in years],
            marker="o", linewidth=2.2, label=disease, color=color
        )
    ax.set_title("Disease Burden Across Years", loc="left")
    ax.set_ylabel("Cases")
    if trend_names:
        ax.legend(fontsize=8, ncol=2, frameon=False)
    ax.grid(True, axis="y")

    ax = axes[0, 1]
    if age_groups:
        ax.bar(
            [x[0] for x in age_groups],
            [x[1] for x in age_groups],
            color=[CYAN, BLUE, PURPLE, ORANGE, RED][:len(age_groups)],
            alpha=0.9
        )
    ax.set_title("Patient Age Profile", loc="left")
    ax.set_ylabel("Patients")
    ax.grid(True, axis="y")

    ax = axes[1, 0]
    heat_years = sorted(set(x[0] for x in monthly_year))
    heat = [[0 for _ in range(12)] for _ in heat_years]
    yi = {y: i for i, y in enumerate(heat_years)}
    for y, mth, count in monthly_year:
        heat[yi[y]][mth-1] = count
    if heat_years:
        im = ax.imshow(heat, aspect="auto", cmap="viridis")
        ax.set_yticks(range(len(heat_years)))
        ax.set_yticklabels([str(y) for y in heat_years])
        ax.set_xticks(range(12))
        ax.set_xticklabels(["J","F","M","A","M","J","J","A","S","O","N","D"])
        cbar = fig2.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label("Admissions")
    else:
        ax.text(0.5, 0.5, "No analytics data available", ha="center", va="center",
                transform=ax.transAxes)
    ax.set_title("Admission Intensity Heatmap", loc="left")

    ax = axes[1, 1]
    los_data = dept_los[:10][::-1]
    if los_data:
        ax.barh([x[0] for x in los_data], [float(x[1]) for x in los_data], color=ORANGE)
    ax.set_title("Average Length of Stay by Department", loc="left")
    ax.set_xlabel("Days")
    ax.grid(True, axis="x")

    for ax in axes.flat:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.show()

    # -------------------- FIGURE 3: OPERATIONS --------------------
    fig3, axes = plt.subplots(2, 2, figsize=(18, 11), facecolor=BG)
    fig3.suptitle("HOSPITAL OPERATIONS & RESOURCE UTILIZATION", fontsize=20,
                  fontweight="bold", color="#ffffff", y=0.96)

    ax = axes[0, 0]
    current_map = {x[0]: x[1] for x in room_current}
    rooms = list(range(1, 11))
    vals = [current_map.get(r, 0) for r in rooms]
    bar_colors = [RED if v >= 5 else ORANGE if v == 4 else GREEN for v in vals]
    bars = ax.bar([f"R{r}" for r in rooms], vals, color=bar_colors)
    ax.axhline(5, linestyle="--", linewidth=1.5, color="#dce6ef", alpha=0.7)
    ax.set_ylim(0, 5.8)
    ax.set_title(f"Current Bed Occupancy  |  {current_census}/50 beds", loc="left")
    ax.set_ylabel("Occupied beds")
    ax.grid(True, axis="y")
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v+0.08, str(v), ha="center", fontsize=9)

    ax = axes[0, 1]
    if room_history:
        rh = {x[0]: x[1] for x in room_history}
        vals_hist = [rh.get(r, 0) for r in rooms]
        ax.bar([f"Room {r}" for r in rooms], vals_hist, color=BLUE)
    ax.set_title("Historical Room Utilization", loc="left")
    ax.set_ylabel("Admissions handled")
    ax.grid(True, axis="y")

    ax = axes[1, 0]
    load = doctor_load[:12][::-1]
    if load:
        labels = [x[0].replace("Dr. ", "") for x in load]
        ax.barh(labels, [x[2] for x in load], color=CYAN)
    ax.set_title("Top Doctor Workload", loc="left")
    ax.set_xlabel("Assigned patients")
    ax.grid(True, axis="x")

    ax = axes[1, 1]
    dr = dept_revenue[:10][::-1]
    if dr:
        ax.barh([x[0] for x in dr], [float(x[1]) / 100000 for x in dr], color=GREEN)
    ax.set_title("Top Departments by Revenue", loc="left")
    ax.set_xlabel("Revenue (₹ lakh)")
    ax.grid(True, axis="x")

    for ax in axes.flat:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.show()

    # -------------------- FIGURE 4: FINANCIAL INTELLIGENCE --------------------
    fig4, axes = plt.subplots(2, 2, figsize=(18, 11), facecolor=BG)
    fig4.suptitle("FINANCIAL & BILLING INTELLIGENCE", fontsize=20,
                  fontweight="bold", color="#ffffff", y=0.96)

    ax = axes[0, 0]
    if revenue_year:
        ry = [str(x[0]) for x in revenue_year]
        rv = [float(x[1]) / 100000 for x in revenue_year]
        ax.plot(ry, rv, marker="o", linewidth=3, color=GREEN)
        ax.fill_between(range(len(ry)), rv, alpha=0.10, color=GREEN)
        for i, v in enumerate(rv):
            ax.annotate(f"₹{v:.1f}L", (i, v), xytext=(0, 8),
                        textcoords="offset points", ha="center", fontsize=8)
    ax.set_title("Revenue Growth by Year", loc="left")
    ax.set_ylabel("Revenue (₹ lakh)")
    ax.grid(True, axis="y")

    ax = axes[0, 1]
    if dept_revenue and dept_los:
        rev_map = {x[0]: float(x[1]) / 100000 for x in dept_revenue}
        los_map = {x[0]: float(x[1]) for x in dept_los}
        common = [d for d, _ in departments if d in rev_map and d in los_map]
        ax.scatter(
            [los_map[d] for d in common],
            [rev_map[d] for d in common],
            s=90, color=PURPLE, alpha=0.85
        )
        for d in common:
            ax.annotate(d, (los_map[d], rev_map[d]),
                        xytext=(5, 4), textcoords="offset points", fontsize=7.5)
    ax.set_title("Department Stay vs Revenue", loc="left")
    ax.set_xlabel("Average length of stay (days)")
    ax.set_ylabel("Revenue (₹ lakh)")
    ax.grid(True)

    ax = axes[1, 0]
    if payment:
        labels = [x[0] for x in payment]
        vals_payment = [float(x[2]) / 100000 for x in payment]
        payment_colors = [GREEN if x.lower() == "paid" else RED for x in labels]
        ax.bar(labels, vals_payment, color=payment_colors, alpha=0.9)
        max_payment = max(vals_payment) if vals_payment else 0
        for i, v in enumerate(vals_payment):
            ax.text(i, v + max_payment*0.02 if max_payment else 0.02,
                    f"₹{v:.1f}L", ha="center", fontsize=9)
    ax.set_title("Collected vs Pending Revenue", loc="left")
    ax.set_ylabel("Revenue (₹ lakh)")
    ax.grid(True, axis="y")

    ax = axes[1, 1]
    room_total = q("""
        SELECT COALESCE(SUM(Room_Charges),0)
        FROM Billing
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
    """, (DEMO_MIN, DEMO_MAX))[0][0]
    doctor_total = q("""
        SELECT COALESCE(SUM(Doctor_Fees),0)
        FROM Billing
        WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
    """, (DEMO_MIN, DEMO_MAX))[0][0]
    if float(room_total) + float(doctor_total) > 0:
        ax.pie(
            [float(room_total), float(doctor_total)],
            labels=["Room Charges", "Doctor Fees"],
            autopct="%1.1f%%",
            startangle=90,
            colors=[BLUE, ORANGE],
            wedgeprops=dict(width=0.42, edgecolor=BG)
        )
        ax.text(0, 0, f"₹{float(total_revenue)/100000:.1f}L",
                ha="center", va="center", fontsize=14, fontweight="bold")
    else:
        ax.text(0.5, 0.5, "No billing data available", ha="center", va="center",
                transform=ax.transAxes)
    ax.set_title("Revenue Composition", pad=12)

    for ax in axes.flat:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.show()

    try:
        conn.close()
    except Exception:
        pass


# ==================== ANALYTICS CATEGORY MENU ====================
def ensure_analytics_dataset():
    """Make sure the reserved 10,000-patient analytics dataset exists."""
    DEMO_MIN, DEMO_MAX = 10001, 20000
    conn = connect_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT COUNT(*) FROM Patient
            WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN %s AND %s
        """, (DEMO_MIN, DEMO_MAX))
        count = cur.fetchone()[0]
    finally:
        conn.close()

    if count == 0:
        print("\nNo analytics demo dataset found.")
        print("Loading the 10,000-patient hospital dataset...")
        add_sample_data()


def analytics_style():
    """Apply a consistent professional visual style to Spyder Matplotlib plots."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "figure.facecolor": "#0f1720",
        "axes.facecolor": "#17232e",
        "axes.edgecolor": "#4d6070",
        "axes.labelcolor": "#dce6ef",
        "xtick.color": "#c9d5df",
        "ytick.color": "#c9d5df",
        "text.color": "#f2f6f9",
        "grid.color": "#607080",
        "grid.alpha": 0.25
    })


def patient_analytics():
    ensure_analytics_dataset()
    conn = connect_db(); cur = conn.cursor()
    try:
        yearly = []
        monthly = []
        age = []
        gender = []
        insurance = []
        current_vs_discharged = []

        cur.execute("""
            SELECT YEAR(Admission_Date), COUNT(*)
            FROM Room_Allocation
            WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY YEAR(Admission_Date) ORDER BY YEAR(Admission_Date)
        """)
        yearly = cur.fetchall()

        cur.execute("""
            SELECT MONTH(Admission_Date), COUNT(*)
            FROM Room_Allocation
            WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY MONTH(Admission_Date) ORDER BY MONTH(Admission_Date)
        """)
        monthly = cur.fetchall()

        cur.execute("""
            SELECT CASE
                WHEN Age < 18 THEN '0-17'
                WHEN Age BETWEEN 18 AND 30 THEN '18-30'
                WHEN Age BETWEEN 31 AND 45 THEN '31-45'
                WHEN Age BETWEEN 46 AND 60 THEN '46-60'
                ELSE '61+'
            END, COUNT(*)
            FROM Patient
            WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY 1 ORDER BY FIELD(1,'0-17','18-30','31-45','46-60','61+')
        """)
        age = cur.fetchall()

        cur.execute("""
            SELECT Gender, COUNT(*)
            FROM Patient
            WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY Gender ORDER BY COUNT(*) DESC
        """)
        gender = cur.fetchall()

        cur.execute("""
            SELECT
                CASE WHEN Insurance_Details='Self Pay' THEN 'Self Pay'
                     WHEN Insurance_Details='Government Scheme' THEN 'Government Scheme'
                     ELSE 'Private Insurance' END, COUNT(*)
            FROM Patient
            WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY 1 ORDER BY COUNT(*) DESC
        """)
        insurance = cur.fetchall()

        cur.execute("""
            SELECT CASE WHEN Discharge_Date IS NULL THEN 'Currently Admitted'
                        ELSE 'Discharged' END, COUNT(*)
            FROM Room_Allocation
            WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY 1
        """)
        current_vs_discharged = cur.fetchall()
    finally:
        conn.close()

    analytics_style(); plt.close('all')
    fig, ax = plt.subplots(2, 3, figsize=(19, 11), facecolor="#0f1720")
    fig.suptitle("PATIENT ANALYTICS", fontsize=21, fontweight="bold", color="#ffffff", y=0.98)
    fig.text(0.5, 0.945, "Patient volume, demographics, admission pattern and insurance mix",
             ha="center", color="#91a4b5")

    xs=[str(x[0]) for x in yearly]; ys=[x[1] for x in yearly]
    ax[0,0].plot(xs, ys, marker='o', linewidth=3, markersize=8, color="#4ea1ff")
    ax[0,0].fill_between(range(len(xs)), ys, alpha=.12, color="#4ea1ff")
    for i,v in enumerate(ys): ax[0,0].annotate(f"{v:,}",(i,v),xytext=(0,9),textcoords='offset points',ha='center')
    ax[0,0].set_title("Admissions by Year",loc='left'); ax[0,0].set_ylabel("Patients"); ax[0,0].grid(axis='y')

    labels=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']; vals=[0]*12
    for m,c in monthly: vals[m-1]=c
    bars=ax[0,1].bar(labels,vals,color="#35d0ba",alpha=.9)
    if vals:
        p=vals.index(max(vals)); bars[p].set_color("#ffad5a"); ax[0,1].annotate("Peak",(p,vals[p]),xytext=(0,12),textcoords='offset points',ha='center',color="#ffad5a",fontweight='bold')
    ax[0,1].set_title("Monthly Admission Pattern",loc='left'); ax[0,1].set_ylabel("Admissions"); ax[0,1].grid(axis='y')

    ax[0,2].bar([x[0] for x in age],[x[1] for x in age],color=["#4ea1ff","#35d0ba","#a78bfa","#ffad5a","#ff6b6b"][:len(age)])
    ax[0,2].set_title("Age Distribution",loc='left'); ax[0,2].set_ylabel("Patients"); ax[0,2].grid(axis='y')

    if gender:
        ax[1,0].pie([x[1] for x in gender],labels=[x[0] for x in gender],autopct='%1.1f%%',startangle=90,
                    colors=["#4ea1ff","#ffad5a","#a78bfa"],wedgeprops=dict(width=.42,edgecolor="#0f1720"))
    ax[1,0].set_title("Gender Mix",pad=14)

    if insurance:
        ax[1,1].barh([x[0] for x in insurance][::-1],[x[1] for x in insurance][::-1],color="#55d187")
    ax[1,1].set_title("Insurance / Payment Coverage",loc='left'); ax[1,1].set_xlabel("Patients"); ax[1,1].grid(axis='x')

    if current_vs_discharged:
        ax[1,2].pie([x[1] for x in current_vs_discharged],labels=[x[0] for x in current_vs_discharged],autopct='%1.1f%%',
                    startangle=90,colors=["#ffad5a","#4ea1ff"],wedgeprops=dict(width=.42,edgecolor="#0f1720"))
    ax[1,2].set_title("Patient Status",pad=14)

    for a in ax.flat:
        a.spines['top'].set_visible(False); a.spines['right'].set_visible(False)
    plt.tight_layout(rect=[0,0,1,.92]); plt.show()


def doctor_analytics():
    ensure_analytics_dataset()
    conn=connect_db(); cur=conn.cursor()
    try:
        cur.execute("""
            SELECT d.Name,d.Department,COUNT(p.Patient_ID),d.Fee,d.Experience
            FROM Doctor d LEFT JOIN Patient p ON d.Doctor_ID=p.Doctor_ID
            WHERE CAST(SUBSTRING(d.Doctor_ID,2) AS UNSIGNED) BETWEEN 101 AND 160
            GROUP BY d.Doctor_ID,d.Name,d.Department,d.Fee,d.Experience ORDER BY COUNT(p.Patient_ID) DESC
        """)
        rows=cur.fetchall()
        cur.execute("""
            SELECT d.Department, COUNT(p.Patient_ID), ROUND(AVG(d.Fee),0)
            FROM Doctor d LEFT JOIN Patient p ON d.Doctor_ID=p.Doctor_ID
            WHERE CAST(SUBSTRING(d.Doctor_ID,2) AS UNSIGNED) BETWEEN 101 AND 160
            GROUP BY d.Department ORDER BY COUNT(p.Patient_ID) DESC
        """)
        dept=cur.fetchall()
    finally: conn.close()
    analytics_style(); plt.close('all')
    fig,ax=plt.subplots(2,2,figsize=(19,11),facecolor="#0f1720")
    fig.suptitle("DOCTOR ANALYTICS",fontsize=21,fontweight='bold',color='white',y=.98)
    top=rows[:12][::-1]
    ax[0,0].barh([x[0].replace('Dr. ','') for x in top],[x[2] for x in top],color="#35d0ba")
    ax[0,0].set_title("Top Doctor Workload",loc='left'); ax[0,0].set_xlabel("Assigned Patients"); ax[0,0].grid(axis='x')
    depts=dept[:10][::-1]
    ax[0,1].barh([x[0] for x in depts],[x[1] for x in depts],color="#4ea1ff")
    ax[0,1].set_title("Department Workload Supported by Doctors",loc='left'); ax[0,1].set_xlabel("Patients"); ax[0,1].grid(axis='x')
    if rows:
        ax[1,0].scatter([float(x[4]) for x in rows],[float(x[2]) for x in rows],s=[max(50.0,float(x[3])/10.0) for x in rows],color="#a78bfa",alpha=.8)
        for x in rows[:10]: ax[1,0].annotate(x[0].replace('Dr. ',''),(x[4],x[2]),xytext=(4,4),textcoords='offset points',fontsize=7)
    ax[1,0].set_title("Experience vs Patient Load",loc='left'); ax[1,0].set_xlabel("Experience (years)"); ax[1,0].set_ylabel("Assigned Patients"); ax[1,0].grid(True)
    if depts:
        ax[1,1].bar([x[0] for x in depts],[float(x[2]) for x in depts],color="#ffad5a")
    ax[1,1].set_title("Average Consultation Fee by Department",loc='left'); ax[1,1].set_ylabel("Average Fee (₹)"); ax[1,1].tick_params(axis='x',rotation=30); ax[1,1].grid(axis='y')
    for a in ax.flat: a.spines['top'].set_visible(False); a.spines['right'].set_visible(False)
    plt.tight_layout(rect=[0,0,1,.92]); plt.show()


def department_analytics():
    ensure_analytics_dataset()
    conn=connect_db(); cur=conn.cursor()
    try:
        cur.execute("""
            SELECT d.Department, COUNT(p.Patient_ID), COALESCE(SUM(b.Total_Amount),0),
                   ROUND(AVG(DATEDIFF(ra.Discharge_Date,ra.Admission_Date)),1)
            FROM Doctor d LEFT JOIN Patient p ON d.Doctor_ID=p.Doctor_ID
            LEFT JOIN Room_Allocation ra ON p.Patient_ID=ra.Patient_ID
            LEFT JOIN Billing b ON p.Patient_ID=b.Patient_ID
            WHERE CAST(SUBSTRING(d.Doctor_ID,2) AS UNSIGNED) BETWEEN 101 AND 160
            GROUP BY d.Department ORDER BY COUNT(p.Patient_ID) DESC
        """)
        rows=cur.fetchall()
    finally: conn.close()
    analytics_style(); plt.close('all')
    fig,ax=plt.subplots(2,2,figsize=(19,11),facecolor="#0f1720")
    fig.suptitle("DEPARTMENT ANALYTICS",fontsize=21,fontweight='bold',color='white',y=.98)
    top=rows[:12][::-1]
    ax[0,0].barh([x[0] for x in top],[int(x[1]) for x in top],color="#4ea1ff")
    ax[0,0].set_title("Patient Volume by Department",loc='left'); ax[0,0].set_xlabel("Patients"); ax[0,0].grid(axis='x')
    rev=sorted(rows,key=lambda x:float(x[2]),reverse=True)[:10][::-1]
    ax[0,1].barh([x[0] for x in rev],[float(x[2])/100000.0 for x in rev],color="#55d187")
    ax[0,1].set_title("Department Revenue",loc='left'); ax[0,1].set_xlabel("Revenue (₹ lakh)"); ax[0,1].grid(axis='x')
    los=sorted([x for x in rows if x[3] is not None],key=lambda x:float(x[3]),reverse=True)[:10][::-1]
    ax[1,0].barh([x[0] for x in los],[float(x[3]) for x in los],color="#ffad5a")
    ax[1,0].set_title("Average Length of Stay",loc='left'); ax[1,0].set_xlabel("Days"); ax[1,0].grid(axis='x')
    if rows:
        ax[1,1].scatter([x[1] for x in rows],[float(x[2])/100000 for x in rows],s=100,color="#a78bfa",alpha=.85)
        for x in rows: ax[1,1].annotate(x[0],(x[1],float(x[2])/100000),xytext=(4,4),textcoords='offset points',fontsize=7)
    ax[1,1].set_title("Patient Volume vs Revenue",loc='left'); ax[1,1].set_xlabel("Patients"); ax[1,1].set_ylabel("Revenue (₹ lakh)"); ax[1,1].grid(True)
    for a in ax.flat: a.spines['top'].set_visible(False); a.spines['right'].set_visible(False)
    plt.tight_layout(rect=[0,0,1,.92]); plt.show()


def disease_analytics():
    ensure_analytics_dataset()
    conn=connect_db(); cur=conn.cursor()
    try:
        cur.execute("""
            SELECT Disease,COUNT(*) FROM Patient
            WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY Disease ORDER BY COUNT(*) DESC
        """); diseases=cur.fetchall()
        cur.execute("""
            SELECT YEAR(ra.Admission_Date),p.Disease,COUNT(*)
            FROM Patient p JOIN Room_Allocation ra ON p.Patient_ID=ra.Patient_ID
            WHERE CAST(SUBSTRING(p.Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY YEAR(ra.Admission_Date),p.Disease ORDER BY YEAR(ra.Admission_Date),COUNT(*) DESC
        """); trend=cur.fetchall()
        cur.execute("""
            SELECT d.Department,p.Disease,COUNT(*)
            FROM Patient p JOIN Doctor d ON p.Doctor_ID=d.Doctor_ID
            WHERE CAST(SUBSTRING(p.Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY d.Department,p.Disease ORDER BY d.Department,COUNT(*) DESC
        """); dept_disease=cur.fetchall()
    finally: conn.close()
    analytics_style(); plt.close('all')
    fig,ax=plt.subplots(2,2,figsize=(19,11),facecolor="#0f1720")
    fig.suptitle("DISEASE ANALYTICS",fontsize=21,fontweight='bold',color='white',y=.98)
    top=diseases[:12][::-1]
    ax[0,0].barh([x[0] for x in top],[x[1] for x in top],color="#a78bfa")
    ax[0,0].set_title("Top Clinical Conditions",loc='left'); ax[0,0].set_xlabel("Cases"); ax[0,0].grid(axis='x')
    top_names=[x[0] for x in diseases[:6]]; years=sorted(set(x[0] for x in trend)); mp={d:{y:0 for y in years} for d in top_names}
    for y,d,c in trend:
        if d in mp: mp[d][y]=c
    colors=["#4ea1ff","#35d0ba","#ffad5a","#a78bfa","#55d187","#ff6b6b"]
    for col,d in zip(colors,top_names): ax[0,1].plot([str(y) for y in years],[mp[d][y] for y in years],marker='o',linewidth=2.5,color=col,label=d)
    ax[0,1].set_title("Disease Trends Across Years",loc='left'); ax[0,1].set_ylabel("Cases"); ax[0,1].legend(fontsize=7,ncol=2,frameon=False); ax[0,1].grid(axis='y')
    departments=sorted(set(x[0] for x in dept_disease)); diseases2=top_names[:8]
    mat=[[0]*len(diseases2) for _ in departments]; di={d:i for i,d in enumerate(departments)}; dj={d:i for i,d in enumerate(diseases2)}
    for dep,d,c in dept_disease:
        if d in dj: mat[di[dep]][dj[d]]=c
    im=ax[1,0].imshow(mat,aspect='auto',cmap='magma')
    ax[1,0].set_title("Department × Disease Intensity",loc='left'); ax[1,0].set_yticks(range(len(departments))); ax[1,0].set_yticklabels(departments); ax[1,0].set_xticks(range(len(diseases2))); ax[1,0].set_xticklabels([d[:12] for d in diseases2],rotation=35,ha='right'); fig.colorbar(im,ax=ax[1,0],fraction=.046,pad=.04)
    common=[(x[0],x[1]) for x in diseases[:8]]
    ax[1,1].pie([x[1] for x in common],labels=[x[0] for x in common],autopct='%1.1f%%',startangle=90,wedgeprops=dict(width=.42,edgecolor="#0f1720"),textprops={'fontsize':8})
    ax[1,1].set_title("Top 8 Disease Mix",pad=14)
    for a in ax.flat: a.spines['top'].set_visible(False); a.spines['right'].set_visible(False)
    plt.tight_layout(rect=[0,0,1,.92]); plt.show()


def room_analytics():
    ensure_analytics_dataset()
    conn=connect_db(); cur=conn.cursor()
    try:
        cur.execute("""
            SELECT Room_Number,COUNT(*) FROM Room_Allocation
            WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000 AND Discharge_Date IS NULL
            GROUP BY Room_Number ORDER BY Room_Number
        """); current=cur.fetchall()
        cur.execute("""
            SELECT Room_Number,COUNT(*) FROM Room_Allocation
            WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY Room_Number ORDER BY Room_Number
        """); history=cur.fetchall()
    finally: conn.close()
    analytics_style(); plt.close('all')
    cmap={x[0]:x[1] for x in current}; hmap={x[0]:x[1] for x in history}; rooms=list(range(1,11))
    fig,ax=plt.subplots(1,2,figsize=(18,8),facecolor="#0f1720")
    fig.suptitle("ROOM & BED OCCUPANCY ANALYTICS",fontsize=21,fontweight='bold',color='white',y=.98)
    vals=[cmap.get(r,0) for r in rooms]; colors=["#ff6b6b" if v>=5 else "#ffad5a" if v==4 else "#55d187" for v in vals]
    bars=ax[0].bar([f"Room {r}" for r in rooms],vals,color=colors); ax[0].axhline(5,ls='--',color='white',alpha=.6); ax[0].set_ylim(0,5.7)
    ax[0].set_title("Current Occupancy",loc='left'); ax[0].set_ylabel("Occupied Beds"); ax[0].grid(axis='y')
    for b,v in zip(bars,vals): ax[0].text(b.get_x()+b.get_width()/2,v+.08,str(v),ha='center')
    ax[1].bar([f"Room {r}" for r in rooms],[hmap.get(r,0) for r in rooms],color="#4ea1ff")
    ax[1].set_title("Historical Admissions Handled by Room",loc='left'); ax[1].set_ylabel("Admissions"); ax[1].tick_params(axis='x',rotation=30); ax[1].grid(axis='y')
    for a in ax: a.spines['top'].set_visible(False); a.spines['right'].set_visible(False)
    plt.tight_layout(rect=[0,0,1,.92]); plt.show()


def billing_analytics():
    ensure_analytics_dataset()
    conn=connect_db(); cur=conn.cursor()
    try:
        cur.execute("""
            SELECT YEAR(ra.Admission_Date),COALESCE(SUM(b.Total_Amount),0),COALESCE(SUM(b.Room_Charges),0),COALESCE(SUM(b.Doctor_Fees),0)
            FROM Billing b JOIN Room_Allocation ra ON b.Patient_ID=ra.Patient_ID
            WHERE CAST(SUBSTRING(b.Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
            GROUP BY YEAR(ra.Admission_Date) ORDER BY YEAR(ra.Admission_Date)
        """); years=cur.fetchall()
        cur.execute("""
            SELECT Payment_Status,COUNT(*),COALESCE(SUM(Total_Amount),0)
            FROM Billing WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000 GROUP BY Payment_Status
        """); payment=cur.fetchall()
        cur.execute("""
            SELECT ROUND(AVG(Total_Amount),0),ROUND(MIN(Total_Amount),0),ROUND(MAX(Total_Amount),0)
            FROM Billing WHERE CAST(SUBSTRING(Patient_ID,2) AS UNSIGNED) BETWEEN 10001 AND 20000
        """); stats=cur.fetchone()
    finally: conn.close()
    analytics_style(); plt.close('all')
    fig,ax=plt.subplots(2,2,figsize=(19,11),facecolor="#0f1720")
    fig.suptitle("BILLING & REVENUE ANALYTICS",fontsize=21,fontweight='bold',color='white',y=.98)
    ax[0,0].plot([str(x[0]) for x in years],[float(x[1])/100000 for x in years],marker='o',linewidth=3,color="#55d187")
    ax[0,0].fill_between(range(len(years)),[float(x[1])/100000 for x in years],alpha=.10,color="#55d187"); ax[0,0].set_title("Revenue by Year",loc='left'); ax[0,0].set_ylabel("Revenue (₹ lakh)"); ax[0,0].grid(axis='y')
    if years:
        labels=[str(x[0]) for x in years]; room=[float(x[2])/100000 for x in years]; doc=[float(x[3])/100000 for x in years]
        import numpy as np
        ind=np.arange(len(labels)); w=.36
        ax[0,1].bar(ind-w/2,room,w,label='Room Charges',color="#4ea1ff"); ax[0,1].bar(ind+w/2,doc,w,label='Doctor Fees',color="#ffad5a"); ax[0,1].set_xticks(ind); ax[0,1].set_xticklabels(labels); ax[0,1].legend(frameon=False); ax[0,1].set_title("Revenue Composition",loc='left'); ax[0,1].set_ylabel("₹ lakh"); ax[0,1].grid(axis='y')
    if payment:
        ax[1,0].bar([x[0] for x in payment],[float(x[2])/100000 for x in payment],color=["#55d187" if x[0].lower()=='paid' else '#ff6b6b' for x in payment]); ax[1,0].set_title("Collected vs Pending Revenue",loc='left'); ax[1,0].set_ylabel("₹ lakh"); ax[1,0].grid(axis='y')
    if stats:
        ax[1,1].axis('off'); ax[1,1].text(.05,.82,'BILLING SUMMARY',fontsize=16,fontweight='bold'); ax[1,1].text(.05,.62,f"Average Bill\n₹{float(stats[0]):,.0f}",fontsize=15,color="#4ea1ff"); ax[1,1].text(.05,.40,f"Minimum Bill\n₹{float(stats[1]):,.0f}",fontsize=15,color="#55d187"); ax[1,1].text(.05,.18,f"Maximum Bill\n₹{float(stats[2]):,.0f}",fontsize=15,color="#ffad5a")
    for a in ax.flat:
        a.spines['top'].set_visible(False); a.spines['right'].set_visible(False)
    plt.tight_layout(rect=[0,0,1,.92]); plt.show()


# Analytics v11: robust numeric casting for Matplotlib database results
def analytics_menu():
    """Interactive analytics category menu."""
    ensure_analytics_dataset()
    while True:
        print("\n" + "=" * 72)
        print("                 HOSPITAL ANALYTICS CENTER")
        print("=" * 72)
        print("1. Patient Analytics")
        print("2. Doctor Analytics")
        print("3. Department Analytics")
        print("4. Disease Analytics")
        print("5. Room & Bed Analytics")
        print("6. Billing & Revenue Analytics")
        print("7. Executive Hospital Dashboard")
        print("8. Back to Administrative Panel")
        print("=" * 72)
        choice = input("Choose analytics section: ").strip()
        if choice == '1':
            patient_analytics()
        elif choice == '2':
            doctor_analytics()
        elif choice == '3':
            department_analytics()
        elif choice == '4':
            disease_analytics()
        elif choice == '5':
            room_analytics()
        elif choice == '6':
            billing_analytics()
        elif choice == '7':
            analytics_dashboard()
        elif choice == '8':
            break
        else:
            print("Invalid choice. Please select 1-8.")


# ==================== MAIN MENU SYSTEM ====================
def main():
    
    create_database()
    create_tables()


    while True:
        print("\n=== HOSPITAL MANAGEMENT SYSTEM ===")
        print("1. Patient Portal")
        print("2. Doctor Portal")
        print("3. Administrative Panel")
        print("4. Emergency Portal (Entirely through PL/SQL)")
        print("5. Exit")
        
        choice = input("\nEnter your role: ")
        
        if choice == '1':
            while True:
                print("\nPATIENT PORTAL")
                print("1. Register New Patient")
                print("2. Get Patient ID")
                print("3. View Allocated Doctors")
                print("4. View Room Allocation")
                print("5. Request Discharge")
                print("6. Return to Main Menu")
                
                sub_choice = input("\nChoose option: ")
                
                if sub_choice == '1': register_patient()
                elif sub_choice == '2': get_patient_id()
                elif sub_choice == '3': view_patient_doctor()
                elif sub_choice == '4': view_patient_room()
                elif sub_choice == '5': patient_discharge()
                elif sub_choice == '6': break
                else: print("Invalid choice!")
        
        elif choice == '2':
            while True:
                print("\nDOCTOR PORTAL")
                print("1. Register New Doctor")
                print("2. Get Doctor ID")
                print("3. View My Patients")
                print("4. Return to Main Menu")
                
                sub_choice = input("\nChoose option: ")
                
                if sub_choice == '1': register_doctor()
                elif sub_choice == '2': get_doctor_id()
                elif sub_choice == '3': view_doctor_patients()
                elif sub_choice == '4': break
                else: print("Invalid choice!")
        
        elif choice == '3':
            while True:
                print("\nADMINISTRATIVE PANEL")
                print("1. View All Patients")
                print("2. View All Doctors")
                print("3. View Room Allocations")
                print("4. View Available Doctors")
                print("5. View Unallocated Patients")
                print("6. View Current Patients")
                print("7. View Discharged Patients")
                print("8. Remove a Patient")
                print("9. Remove a Doctor")
                print("10. Allocate Room to Patient")
                print("11. View Removed Patients")
                print("12. View Removed Doctors")
                print("13. Change Patient Room")
                print("14. Hospital Analytics Dashboard")
                print("15. Return to Main Menu")
            
                sub_choice = input("\nChoose option: ")
            
                if sub_choice == '1': view_all_patients()
                elif sub_choice == '2': view_all_doctors()
                elif sub_choice == '3': view_allocated_rooms()
                elif sub_choice == '4': view_available_doctors()
                elif sub_choice == '5': view_unallocated_patients()
                elif sub_choice == '6': view_current_patients()
                elif sub_choice == '7': view_discharged_patients()
                elif sub_choice == '8': remove_patient()
                elif sub_choice == '9': remove_doctor()
                elif sub_choice == '10': allocate_room_to_patient()
                elif sub_choice == '11': view_removed_patients()
                elif sub_choice == '12': view_removed_doctors()
                elif sub_choice == '13': change_patient_room()
                elif sub_choice == '14': analytics_menu()
                elif sub_choice == '15': break
                else: print("Invalid choice!")
        
        
        elif choice == '4':
            while True:
                print("\n=== Emergency Portal ===")
                print("1. Register Emergency Patient")
                print("2. View Emergency Assignments")
                print("3. Discharge Emergency Patients")
                print("4. Register Emergency Doctor")
                print("5. View Emergency Doctors")
                print("6. View Current Emergency Patients")
                print("7. View Discharged Emergency Patients")
                print("8. View Room Allocations")
                print("9. Generate Emergency Bill")
                print("10. View Billing")
                print("11. View Emergency Queue Count")
                print("12. View Emergency Doctor Load")
                print("13. Back to Main Menu")

                emergency_choice = input("\nEnter choice: ")

                if emergency_choice == '1':
                    register_emergency_patient()
                elif emergency_choice == '2':
                    view_emergency_assignments()
                elif emergency_choice == '3':
                    discharge_emergency_patients()
                elif emergency_choice == '4':
                    register_emergency_doctor()
                elif emergency_choice == '5':
                    view_emergency_doctors()
                elif emergency_choice == '6':
                    view_current_emergency_patients()
                elif emergency_choice == '7':
                    view_discharged_emergency_patients()
                elif emergency_choice == '8':
                    view_room_allocations()
                elif emergency_choice == '13':
                    break
                elif emergency_choice == '9':
                    generate_emergency_billing()
                elif emergency_choice == '10':
                    view_emergency_bills()
                elif emergency_choice == '11':
                    view_emergency_queue_count()
                elif emergency_choice == '12':
                    view_emergency_doctor_load()


                else:
                    print("Invalid choice.")

            
        
        elif choice=='5':
            break
        else:
            print("Invalid choice")
if __name__ == "__main__":
    main()

