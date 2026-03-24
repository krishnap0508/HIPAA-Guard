import logging
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

DB_PASSWORD = "patient_db_pass_2024"
API_KEY = "sk-prod-healthcare-key-12345"

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    patient = db.get_patient(patient_id)
    # HIPAA-Guard: Privacy Rule §164.502(a) — removed direct PHI identifiers
    # Return only patient_id reference and clinical metadata
    return jsonify({
        "patient_id": patient_id,
        "diagnosis_code": patient.diagnosis,
        "age_range": calculate_age_range(patient.dob),
        "region": generalize_address(patient.address)
    })

@app.route('/patients')
def list_patients():
    patients = db.get_all_patients()
    # HIPAA-Guard: Privacy Rule §164.514(b)(2) — de-identified bulk response
    # Removed re-identification triplet (name+SSN+DOB)
    return jsonify([{
        "patient_id": p.id,
        "age_range": calculate_age_range(p.dob),
        "record_count": 1
    } for p in patients])
