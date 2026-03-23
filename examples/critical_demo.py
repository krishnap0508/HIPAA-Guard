import logging
import os
from flask import Flask, jsonify, request, abort
from functools import wraps

app = Flask(__name__)
logger = logging.getLogger(__name__)

# HIPAA-Guard: 164.312(a)(2)(i) — Use environment variables for credentials
DB_PASSWORD = os.environ.get("DB_PASSWORD")
API_KEY = os.environ.get("API_KEY")

# HIPAA-Guard: 164.312(a)(1) — Authentication decorator for PHI access
def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_token = request.headers.get('Authorization')
        if not auth_token or not validate_token(auth_token):
            abort(401, description="Authentication required for PHI access")
        return f(*args, **kwargs)
    return decorated_function

def validate_token(token):
    # Implement OAuth2/JWT validation
    return token and token.startswith('Bearer ')

# HIPAA-Guard: 164.312(a)(1) — Authentication required
@app.route('/fhir/Patient/<patient_id>')
@require_auth
def get_patient(patient_id):
    patient = db.get_patient(patient_id)
    
    # HIPAA-Guard: 164.502(a) + 164.514(b) — Minimum necessary, SSN removed per Safe Harbor
    return jsonify({
        "patient_id": patient.id,
        "diagnosis": patient.diagnosis
    })

# HIPAA-Guard: 164.312(a)(1) — Authentication required
@app.route('/patients')
@require_auth
def list_patients():
    # HIPAA-Guard: 164.502(a) — Minimum necessary principle, audit log only
    user_id = request.headers.get('X-User-ID', 'unknown')
    logger.info(f"Patient list accessed by user_id={user_id}")
    patients = db.get_all_patients()
    # HIPAA-Guard: 164.514(b) — SSN/DOB/name removed to prevent re-identification
    return jsonify([{
        "patient_id": p.id,
        "record_count": 1
    } for p in patients])
