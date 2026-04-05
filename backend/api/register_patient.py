from flask import request, jsonify
from backend.database.db import get_db

def register_patient():
    data = request.json
    
    # Input Validation
    name = data.get("name")
    age = data.get("age")
    condition = data.get("condition")
    caretaker_name = data.get("caretaker_name")
    caretaker_phone = data.get("caretaker_phone")
    caretaker_email = data.get("caretaker_email")

    if not name or not age:
        return jsonify({"error": "Missing required patient fields (name, age)"}), 400

    db = get_db()
    cur = db.cursor()

    try:
        # Insert Patient
        cur.execute(
            "INSERT INTO patients(name, age, condition) VALUES (?, ?, ?)",
            (name, age, condition)
        )
        patient_id = cur.lastrowid

        # Insert Caretaker (if provided)
        if caretaker_name:
            cur.execute(
                "INSERT INTO caretakers(name, phone, email, patient_id) VALUES (?, ?, ?, ?)",
                (caretaker_name, caretaker_phone, caretaker_email, patient_id)
            )

        db.commit()
        return jsonify({
            "status": "success",
            "message": "Patient registered",
            "patient_id": patient_id
        })

    except Exception as e:
        db.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        db.close()
