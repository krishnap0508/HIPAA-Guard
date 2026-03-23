import logging
import os
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

# HIPAA-Guard: §164.312(a)(1) — credentials moved to environment variables
DB_PASSWORD = os.environ.get('DB_PASSWORD')
API_KEY = os.environ.get('API_KEY')

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    patient = db.get_patient(patient_id)
    # HIPAA-Guard: §164.514 — PHI removed; return patient_id reference only
    return jsonify({
        "patient_id": patient_id,
        "status": "active"
    })

@app.route('/patients')
def list_patients():
    patients = db.get_all_patients()
    # HIPAA-Guard: §164.514 — PHI removed; return patient_id references only
    return jsonify([{
        "patient_id": p.id,
        "status": "active"
    } for p in patients])
