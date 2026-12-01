
from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "hospital_secret_key"


# DATABASE CONNECTION
def get_db():
    conn = sqlite3.connect("hospital.db")
    conn.row_factory = sqlite3.Row
    return conn


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# PATIENT PAGE
@app.route("/patient")
def patient():
    return render_template("patient.html")


# DOCTOR PAGE
@app.route("/doctor")
def doctor():
    return render_template("doctor.html")


# PATIENT REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        conn = get_db()

        try:
            conn.execute("""
                INSERT INTO patients
                (name, age, gender, phone, password)
                VALUES (?, ?, ?, ?, ?)
            """, (
                request.form["name"],
                request.form["age"],
                request.form["gender"],
                request.form["phone"],
                request.form["password"]
            ))

            conn.commit()
            flash("Registration successful!")
            return redirect(url_for("patient_login"))

        except sqlite3.IntegrityError:
            flash("Phone number already registered!")

        finally:
            conn.close()

    return render_template("register.html")


# PATIENT LOGIN
@app.route("/patient_login", methods=["GET", "POST"])
def patient_login():

    if request.method == "POST":

        conn = get_db()

        user = conn.execute("""
            SELECT * FROM patients
            WHERE phone=? AND password=?
        """, (
            request.form["phone"],
            request.form["password"]
        )).fetchone()

        conn.close()

        if user:
            session.clear()
            session["patient_id"] = user["id"]
            session["role"] = "patient"

            return redirect(url_for("patient_dashboard"))

        flash("Invalid phone or password!")

    return render_template("patient_login.html")


# PATIENT DASHBOARD
@app.route("/patient_dashboard")
def patient_dashboard():

    if session.get("role") != "patient":
        return redirect(url_for("patient_login"))

    conn = get_db()

    user = conn.execute("""
        SELECT * FROM patients WHERE id=?
    """, (session["patient_id"],)).fetchone()

    conn.close()

    return render_template(
        "patient_dashboard.html",
        patient=user
    )


# PATIENT PROFILE
@app.route("/profile")
def profile():

    if session.get("role") != "patient":
        return redirect(url_for("patient_login"))

    conn = get_db()

    user = conn.execute("""
        SELECT id, name, age, gender, phone
        FROM patients WHERE id=?
    """, (session["patient_id"],)).fetchone()

    conn.close()

    return render_template("profile.html", user=user)


# VIEW DOCTORS
@app.route("/doctors")
def doctors():

    if session.get("role") != "patient":
        return redirect(url_for("patient_login"))

    conn = get_db()

    records = conn.execute("""
        SELECT id, name, specialization FROM doctors
    """).fetchall()

    conn.close()

    return render_template("doctors.html", doctors=records)


# BOOK APPOINTMENT
@app.route("/book_appointment", methods=["GET", "POST"])
def book_appointment():

    if session.get("role") != "patient":
        return redirect(url_for("patient_login"))

    conn = get_db()

    if request.method == "POST":

        doctor_id = request.form["doctor_id"]
        date = request.form["date"]

        doctor = conn.execute("""
            SELECT id FROM doctors WHERE id=?
        """, (doctor_id,)).fetchone()

        if doctor and date:

            conn.execute("""
                INSERT INTO appointments
                (patient_id, doctor_id, date)
                VALUES (?, ?, ?)
            """, (
                session["patient_id"],
                doctor_id,
                date
            ))

            conn.commit()
            flash("Appointment booked successfully!")

        else:
            flash("Invalid doctor!")

        conn.close()
        return redirect(url_for("my_appointments"))

    records = conn.execute("""
        SELECT * FROM doctors
    """).fetchall()

    conn.close()

    return render_template(
        "book_appointment.html",
        doctors=records
    )


# PATIENT APPOINTMENTS
@app.route("/my_appointments")
def my_appointments():

    if session.get("role") != "patient":
        return redirect(url_for("patient_login"))

    conn = get_db()

    records = conn.execute("""
        SELECT appointments.id,
               appointments.date,
               appointments.status,
               doctors.name,
               doctors.specialization
        FROM appointments
        JOIN doctors
        ON appointments.doctor_id = doctors.id
        WHERE appointments.patient_id=?
    """, (session["patient_id"],)).fetchall()

    conn.close()

    return render_template(
        "my_appointments.html",
        appointments=records
    )


# DOCTOR LOGIN
@app.route("/doctor_login", methods=["GET", "POST"])
def doctor_login():

    if request.method == "POST":

        conn = get_db()

        user = conn.execute("""
            SELECT * FROM doctors
            WHERE id=? AND password=?
        """, (
            request.form["doctor_id"],
            request.form["password"]
        )).fetchone()

        conn.close()

        if user:
            session.clear()
            session["doctor_id"] = user["id"]
            session["role"] = "doctor"

            return redirect(url_for("doctor_dashboard"))

        flash("Invalid Doctor ID or Password!")

    return render_template("doctor_login.html")


# DOCTOR DASHBOARD
@app.route("/doctor_dashboard")
def doctor_dashboard():

    if session.get("role") != "doctor":
        return redirect(url_for("doctor_login"))

    conn = get_db()

    user = conn.execute("""
        SELECT * FROM doctors WHERE id=?
    """, (session["doctor_id"],)).fetchone()

    conn.close()

    return render_template(
        "doctor_dashboard.html",
        doctor=user
    )


# VIEW ALL PATIENTS
@app.route("/patients")
def patients():

    if session.get("role") != "doctor":
        return redirect(url_for("doctor_login"))

    conn = get_db()

    records = conn.execute("""
        SELECT id, name, age, gender, phone
        FROM patients
    """).fetchall()

    conn.close()

    return render_template("patients.html", patients=records)


# DOCTOR APPOINTMENTS
@app.route("/doctor_appointments")
def doctor_appointments():

    if session.get("role") != "doctor":
        return redirect(url_for("doctor_login"))

    conn = get_db()

    records = conn.execute("""
        SELECT appointments.id,
               patients.name,
               appointments.date,
               appointments.status
        FROM appointments
        JOIN patients
        ON appointments.patient_id = patients.id
        WHERE appointments.doctor_id=?
    """, (session["doctor_id"],)).fetchall()

    conn.close()

    return render_template(
        "doctor_appointments.html",
        appointments=records
    )


# UPDATE APPOINTMENT STATUS
@app.route("/update_status/<int:id>", methods=["POST"])
def update_status(id):

    if session.get("role") != "doctor":
        return redirect(url_for("doctor_login"))

    status = request.form["status"]

    if status not in ["Pending","Confirmed", "Completed", "Cancelled"]:
        flash("Invalid status!")
        return redirect(url_for("doctor_appointments"))

    conn = get_db()

    result = conn.execute("""
        UPDATE appointments
        SET status=?
        WHERE id=? AND doctor_id=?
    """, (
        status,
        id,
        session["doctor_id"]
    ))

    conn.commit()
    conn.close()

    if result.rowcount:
        flash("Appointment status updated!")
    else:
        flash("Appointment not found!")

    return redirect(url_for("doctor_appointments"))


# LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


# RUN FLASK
if __name__ == "__main__":
    app.run(debug=True)