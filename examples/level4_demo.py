import logging
import os
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

# HIPAA-Guard: §164.312(a)(2)(i) — credentials externalized to prevent unauthorized access
DB_PASSWORD = os.environ.get('DB_PASSWORD')
API_KEY = os.environ.get('API_KEY')

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    patient = db.get_patient(patient_id)
    # HIPAA-Guard: §164.502(a), §164.514(b)(2) — SSN removed, PHI minimized to necessary fields
    return jsonify({
        "patient_id": patient_id,
        "diagnosis": patient.diagnosis
    })

@app.route('/patients')
def list_patients():
    patients = db.get_all_patients()
    # HIPAA-Guard: §164.502(a), §164.514(b)(2) — SSN removed, identifiers minimized
    return jsonify([{
        "patient_id": p.id
    } for p in patients])
