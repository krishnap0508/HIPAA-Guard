import logging
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

DB_PASSWORD = "patient_db_pass_2024"
API_KEY = "sk-prod-healthcare-key-12345"

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    patient = db.get_patient(patient_id)
    return jsonify({
        "name": patient.name,
        "ssn": patient.ssn,
        "diagnosis": patient.diagnosis,
        "dob": patient.dob,
        "address": patient.address
    })

@app.route('/patients')
def list_patients():
    patients = db.get_all_patients()
    return jsonify([{
        "name": p.name,
        "ssn": p.ssn,
        "dob": p.dob
    } for p in patients])
