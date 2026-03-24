import logging
import os
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

# HIPAA-Guard: §164.312(a)(2)(i) — credentials moved to environment variables
DB_PASSWORD = os.environ.get('DB_PASSWORD')
API_KEY = os.environ.get('API_KEY')

@app.route('/fhir/Patient/<patient_id>')
def get_patient(patient_id):
    # HIPAA-Guard: §164.312(e)(1), §164.514(b) — PHI fields removed, return safe reference only
    patient = db.get_patient(patient_id)
    logger.info(f"Patient access: {patient_id}")
    return jsonify({
        "patient_id": patient_id,
        "resource_type": "Patient",
        "status": "active"
    })

# HIPAA-Guard: §164.308(a)(4), §164.514(b) — bulk enumeration endpoint removed to prevent mass PHI disclosure
# Original /patients endpoint disabled - implement role-based access and pagination if needed
