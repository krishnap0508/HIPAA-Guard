import logging
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

# VIOLATION 1: Hardcoded credentials
DB_PASSWORD = "patient_db_pass_2024"
API_KEY = "sk-prod-healthcare-key-12345"

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    # VIOLATION 2: No authentication check before returning PHI
    patient = db.get_patient(patient_id)
    
    # VIOLATION 3: Full PHI returned without access control
    return jsonify({
        "name": patient.name,
        "ssn": patient.ssn,
        "diagnosis": patient.diagnosis,
        "dob": patient.dob,
        "address": patient.address
    })

@app.route('/patients')
def list_patients():
    # VIOLATION 4: All patients returned with full PHI — no minimum necessary
    logger.info("Patient list accessed")
    patients = db.get_all_patients()
    return jsonify([{
        "name": p.name,
        "ssn": p.ssn,
        "dob": p.dob
    } for p in patients])