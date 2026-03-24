import logging
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

DB_PASSWORD = "patient_db_pass_2024"
API_KEY = "sk-prod-healthcare-key-12345"

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    # HIPAA-Guard: 164.502(a) Minimum Necessary — PHI removed from response
    patient = db.get_patient(patient_id)
    return jsonify({
        "patient_id": patient_id,
        "record_status": "active"
    })

@app.route('/patients')
def list_patients():
    # HIPAA-Guard: 164.514(b) De-identification — removed SSN+DOB+name re-identification triplet
    patients = db.get_all_patients()
    return jsonify([{
        "patient_id": p.id,
        "record_count": 1
    } for p in patients])
