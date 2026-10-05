import pymysql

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
    conn = connect_db()
    cursor = conn.cursor()

    # 1️⃣ Doctors - 25 entries with lowercase specializations
    doctors = [
        ("D1", "Dr. Rajesh Sharma", "cardiology", 1000, "9876543201", "Heart", "MD", "2022-01-01", 10),
        ("D2", "Dr. Priya Singh", "endocrinology", 900, "9876543202", "Diabetes", "MD", "2022-02-01", 9),
        ("D3", "Dr. Anil Gupta", "pulmonology", 950, "9876543203", "Lungs", "MD", "2022-03-01", 8),
        ("D4", "Dr. Sunita Reddy", "oncology", 1200, "9876543204", "Cancer", "MD", "2022-04-01", 12),
        ("D5", "Dr. Vikram Patel", "general medicine", 800, "9876543205", "General", "MD", "2022-05-01", 7),
        ("D6", "Dr. Meera Joshi", "neurology", 1100, "9876543206", "Brain", "MD", "2022-06-01", 10),
        ("D7", "Dr. Karan Verma", "orthopedics", 1000, "9876543207", "Bones", "MD", "2022-07-01", 8),
        ("D8", "Dr. Sneha Iyer", "gastroenterology", 950, "9876543208", "Digestive", "MD", "2022-08-01", 9),
        ("D9", "Dr. Mohan Krishnan", "urology", 1000, "9876543209", "Kidneys", "MD", "2022-09-01", 11),
        ("D10", "Dr. Ritu Chawla", "pediatrics", 850, "9876543210", "Children", "MD", "2022-10-01", 6),
        ("D11", "Dr. Arjun Tiwari", "dermatology", 900, "9876543211", "Skin", "MD", "2022-11-01", 7),
        ("D12", "Dr. Bhavna Shah", "ent", 850, "9876543212", "ENT", "MD", "2022-12-01", 5),
        ("D13", "Dr. Rahul Bansal", "nephrology", 950, "9876543213", "Kidneys", "MD", "2022-01-15", 9),
        ("D14", "Dr. Tanya Deshmukh", "gynecology", 950, "9876543214", "Women", "MD", "2022-02-15", 8),
        ("D15", "Dr. Manish Khanna", "rheumatology", 950, "9876543215", "Joints", "MD", "2022-03-15", 8),
        ("D16", "Dr. Nidhi Bajaj", "psychiatry", 950, "9876543216", "Mental Health", "MD", "2022-04-15", 9),
        ("D17", "Dr. Saurabh Saxena", "ophthalmology", 900, "9876543217", "Eyes", "MD", "2022-05-15", 6),
        ("D18", "Dr. Aisha Farooqi", "immunology", 950, "9876543218", "Immunity", "MD", "2022-06-15", 7),
        ("D19", "Dr. Neeraj Yadav", "infectious diseases", 1000, "9876543219", "Infections", "MD", "2022-07-15", 11),
        ("D20", "Dr. Shruti Kaur", "hematology", 950, "9876543220", "Blood", "MD", "2022-08-15", 5),
        ("D21", "Dr. Pankaj Suri", "allergy", 850, "9876543221", "Immunity", "MD", "2022-09-15", 6),
        ("D22", "Dr. Anuradha Sen", "plastic surgery", 1200, "9876543222", "Surgery", "MD", "2022-10-15", 7),
        ("D23", "Dr. Kiran Ahuja", "geriatrics", 850, "9876543223", "Elder Care", "MD", "2022-11-15", 8),
        ("D24", "Dr. Ravi Kapoor", "pain medicine", 900, "9876543224", "Pain", "MD", "2022-12-15", 9),
        ("D25", "Dr. Alka Sharma", "sports medicine", 950, "9876543225", "Sports", "MD", "2023-01-15", 6)
    ]

    # 2️⃣ Patients - 50 patients  
    patients = []
    for i in range(50): 
        doctor_idx = i // 3  # 3 patients per doctor
        doc_id = doctors[doctor_idx][0]
        specialization = doctors[doctor_idx][2].lower()

        patients.append((
            f"P{i+1}",                   # Patient_ID
            f"Sample Patient {i+1}",     # Name
            20 + (i % 50),               # Age (20-69)
            "Male" if i % 2 == 0 else "Female",
            f"{100+i} Main Street",      # Address
            f"9{str(i+1).zfill(9)}",     # Contact
            ["A+", "B+", "O+", "AB+"][i % 4],  # Blood Type
            f"8{str(i+1).zfill(9)}",     # Emergency Contact
            f"INS-{chr(65 + i%26)}",     # Insurance
            specialization,              # Disease matches doctor's specialization
            doc_id                       # Direct doctor assignment
        ))

    # 3️⃣ Insert Data
    cursor.executemany('''INSERT INTO Doctor 
        (Doctor_ID, Name, Specialization, Fee, Contact, Department, Qualification, Date_of_Joining, Experience)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)''', doctors)

    cursor.executemany('''INSERT INTO Patient 
        (Patient_ID, Name, Age, Gender, Address, Contact, Blood_Type, 
         Emergency_Contact, Insurance_Details, Disease, Doctor_ID)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)''', patients)

    # 4️⃣ Room Allocations 
    for i in range(50): 
        room_num = (i % 10) + 1  # 15 rooms (1-15)
        admission_date = f"2023-01-{(i%28)+1:02d}"
        
        cursor.execute('''INSERT INTO Room_Allocation 
            (Room_Number, Patient_ID, Admission_Date)
            VALUES (%s, %s, %s)''', 
            (room_num, f"P{i+1}", admission_date))

    conn.commit()
    conn.close()
    print("✅ Sample data loaded successfully!")
    print("25 Doctors, 75 Patients (3 per doctor), 15 Rooms (5 patients each)")



    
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
                print("14. Return to Main Menu")
            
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
                elif sub_choice == '14': break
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

