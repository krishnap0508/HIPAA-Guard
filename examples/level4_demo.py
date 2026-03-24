import logging
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

DB_PASSWORD = "patient_db_pass_2024"
API_KEY = "sk-prod-healthcare-key-12345"

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    patient = db.get_patient(patient_id)
    # HIPAA-Guard: 164.502(a), 164.514(b) — minimum necessary, remove direct identifiers
    return jsonify({
        "patient_id": patient_id,
        "status": "active"
    })

@app.route('/patients')
def list_patients():
    patients = db.get_all_patients()
    # HIPAA-Guard: 164.514(b) Safe Harbor — remove re-identification risk
    return jsonify([{
        "patient_id": p.id,
        "status": "active"
    } for p in patients])
