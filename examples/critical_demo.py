import logging
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

# VIOLATION 1: Hardcoded credentials
DB_PASSWORD = "patient_db_pass_2024"
API_KEY = "sk-prod-healthcare-key-12345"

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    # HIPAA-Guard: §164.312(a)(1) — authentication required before PHI access
    if not authenticate_request():
        return jsonify({"error": "Unauthorized"}), 401
    
    if not authorize_patient_access(patient_id):
        return jsonify({"error": "Forbidden"}), 403
    
    patient = db.get_patient(patient_id)
    
    # HIPAA-Guard: §164.514(b) — remove direct identifiers, minimize exposure
    return jsonify({
        "patient_id": patient_id,
        "birth_year": patient.dob[:4] if patient.dob else None,
        "diagnosis_code": patient.diagnosis_code
    })

@app.route('/patients')
def list_patients():
    # HIPAA-Guard: §164.312(a)(1) — authentication required
    if not authenticate_request():
        return jsonify({"error": "Unauthorized"}), 401
    
    # HIPAA-Guard: §164.502(b) — minimum necessary principle
    logger.info("Patient list accessed by user")
    patients = db.get_all_patients()
    return jsonify([{
        "patient_id": p.id,
        "initials": p.name[0] if p.name else None
    } for p in patients])