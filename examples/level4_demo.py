import logging
import os
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

# HIPAA-Guard: 164.312(a)(2)(i) — credentials moved to environment variables
DB_PASSWORD = os.getenv('DB_PASSWORD')
API_KEY = os.getenv('API_KEY')

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    patient = db.get_patient(patient_id)
    # HIPAA-Guard: 164.514(b) — removed SSN, name, DOB, address to prevent re-identification
    # Return only patient_id reference and non-identifying clinical data
    return jsonify({
        "patient_id": patient_id,
        "diagnosis": patient.diagnosis
    })

@app.route('/patients')
def list_patients():
    patients = db.get_all_patients()
    # HIPAA-Guard: 164.514(b) — removed SSN, name, DOB per minimum necessary principle
    return jsonify([{
        "patient_id": p.id
    } for p in patients])
