import logging
import os
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

# HIPAA-Guard: 45 CFR 164.312(a)(2)(i) — credentials moved to environment
DB_PASSWORD = os.environ.get("DB_PASSWORD")
API_KEY = os.environ.get("API_KEY")

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    patient = db.get_patient(patient_id)
    # HIPAA-Guard: 45 CFR 164.514(b) — SSN removed, identifiers reduced
    return jsonify({
        "patient_id": patient_id,
        "diagnosis": patient.diagnosis
    })

@app.route('/patients')
def list_patients():
    patients = db.get_all_patients()
    # HIPAA-Guard: 45 CFR 164.514(b) — SSN removed, Safe Harbor compliance
    return jsonify([{
        "patient_id": p.id
    } for p in patients])
