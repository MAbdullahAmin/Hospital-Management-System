import sqlite3

# CONNECT TO DATABASE
conn = sqlite3.connect("hospital.db")
cursor = conn.cursor()


# CREATE TABLES
cursor.execute("""
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    gender TEXT,
    phone TEXT UNIQUE,
    password TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    specialization TEXT,
    password TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    doctor_id INTEGER,
    date TEXT,
    status TEXT DEFAULT 'Pending',
    FOREIGN KEY(patient_id) REFERENCES patients(id),
    FOREIGN KEY(doctor_id) REFERENCES doctors(id)
)
""")

conn.commit()

# ADD DEFAULT DOCTORS
cursor.execute("SELECT COUNT(*) FROM doctors")

if cursor.fetchone()[0] == 0:
    doctors = [
        ("Dr. Ahmed", "Cardiologist", "123"),
        ("Dr. Sara", "Dermatologist", "456"),
        ("Dr. Ali", "Neurologist", "789")
    ]

    cursor.executemany("""
    INSERT INTO doctors (name, specialization, password)
    VALUES (?, ?, ?)
    """, doctors)

    conn.commit()


# PATIENT REGISTRATION
def patient_register():

    print("\n===== PATIENT REGISTRATION =====")

    name = input("Enter Name: ")
    age = input("Enter Age: ")
    gender = input("Enter Gender: ")
    phone = input("Enter Phone: ")
    password = input("Create Password: ")

    try:
        cursor.execute("""
        INSERT INTO patients (name, age, gender, phone, password)
        VALUES (?, ?, ?, ?, ?)
        """, (name, age, gender, phone, password))

        conn.commit()

        print("Patient registered successfully!")
        print("Your Patient ID:", cursor.lastrowid)

    except sqlite3.IntegrityError:
        print("Phone number already registered!")

# PATIENT LOGIN
def patient_login():

    print("\n===== PATIENT LOGIN =====")

    phone = input("Enter Phone: ")
    password = input("Enter Password: ")

    cursor.execute("""
    SELECT * FROM patients
    WHERE phone=? AND password=?
    """, (phone, password))

    patient = cursor.fetchone()

    if patient:
        print("Login Successful!")
        patient_menu(patient)
    else:
        print("Invalid phone or password!")


# VIEW DOCTORS
def view_doctors():

    cursor.execute("SELECT id, name, specialization FROM doctors")

    print("\n===== AVAILABLE DOCTORS =====")

    for doctor in cursor.fetchall():
        print("ID:", doctor[0])
        print("Name:", doctor[1])
        print("Specialization:", doctor[2])
        print("----------------------")


# BOOK APPOINTMENT
def book_appointment(patient):

    view_doctors()

    try:
        doctor_id = int(input("Enter Doctor ID: "))
    except ValueError:
        print("Invalid doctor ID!")
        return

    cursor.execute(
        "SELECT id FROM doctors WHERE id=?",
        (doctor_id,)
    )

    if not cursor.fetchone():
        print("Doctor not found!")
        return

    date = input("Enter Appointment Date (DD-MM-YYYY): ")

    cursor.execute("""
    INSERT INTO appointments (patient_id, doctor_id, date)
    VALUES (?, ?, ?)
    """, (patient[0], doctor_id, date))

    conn.commit()

    print("Appointment booked successfully!")


# VIEW PATIENT APPOINTMENTS
def patient_appointments(patient):

    cursor.execute("""
    SELECT doctors.name, appointments.date, appointments.status
    FROM appointments
    JOIN doctors ON appointments.doctor_id = doctors.id
    WHERE appointments.patient_id=?
    """, (patient[0],))

    records = cursor.fetchall()

    print("\n===== MY APPOINTMENTS =====")

    if not records:
        print("No appointments found.")

    for record in records:
        print("Doctor:", record[0])
        print("Date:", record[1])
        print("Status:", record[2])
        print("----------------------")


# PATIENT MENU
def patient_menu(patient):

    while True:

        print("\n===== PATIENT DASHBOARD =====")
        print("1. View My Profile")
        print("2. View Doctors")
        print("3. Book Appointment")
        print("4. View My Appointments")
        print("5. Logout")

        choice = input("Enter Choice: ")

        if choice == "1":

            print("\nPatient ID:", patient[0])
            print("Name:", patient[1])
            print("Age:", patient[2])
            print("Gender:", patient[3])
            print("Phone:", patient[4])

        elif choice == "2":
            view_doctors()

        elif choice == "3":
            book_appointment(patient)

        elif choice == "4":
            patient_appointments(patient)

        elif choice == "5":
            break

        else:
            print("Invalid Choice!")


# DOCTOR LOGIN
def doctor_login():

    print("\n===== DOCTOR LOGIN =====")

    try:
        doctor_id = int(input("Enter Doctor ID: "))
    except ValueError:
        print("Invalid ID!")
        return

    password = input("Enter Password: ")

    cursor.execute("""
    SELECT * FROM doctors
    WHERE id=? AND password=?
    """, (doctor_id, password))

    doctor = cursor.fetchone()

    if doctor:
        print("Welcome", doctor[1])
        doctor_menu(doctor)
    else:
        print("Invalid Doctor ID or Password!")


# VIEW ALL PATIENTS
def view_patients():

    cursor.execute("""
    SELECT id, name, age, gender, phone FROM patients
    """)

    print("\n===== REGISTERED PATIENTS =====")

    records = cursor.fetchall()

    if not records:
        print("No patients registered.")

    for patient in records:
        print("Patient ID:", patient[0])
        print("Name:", patient[1])
        print("Age:", patient[2])
        print("Gender:", patient[3])
        print("Phone:", patient[4])
        print("----------------------")


# DOCTOR APPOINTMENTS