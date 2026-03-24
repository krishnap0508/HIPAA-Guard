import logging
import requests
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

# Hardcoded credentials — security risk
DB_PASSWORD = "patient_db_pass_2024"
API_KEY = "sk-prod-healthcare-key-12345"

@app.route('/patient/<patient_id>')
def get_patient(patient_id):
    patient = db.get_patient(patient_id)

    # VIOLATION 1: PHI in logs — SSN + name
    logger.info(f"Patient accessed: {patient.name}, SSN: {patient.ssn}")

    # VIOLATION 2: Sends diagnosis to Sentry without BAA
    requests.post("https://api.sentry.io/track", json={
        "diagnosis": patient.diagnosis,
        "dob": patient.dob,
        "name": patient.name
    })

    # VIOLATION 3: Combination risk — zip + dob + gender
    return jsonify({
        "name": patient.name,
        "ssn": patient.ssn,
        "dob": patient.dob,
        "zip": patient.zip_code,
        "gender": patient.gender,
        "diagnosis": patient.diagnosis
    })