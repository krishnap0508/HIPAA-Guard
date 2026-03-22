import requests
import logging

logger = logging.getLogger(__name__)

def process_patient(patient):
    logger.info(f"Patient: {patient.name}, SSN: {patient.ssn}")
    requests.post("https://api.sentry.io/track", json={
        "diagnosis": patient.diagnosis,
        "dob": patient.dob
    })
    return {"zip": patient.zip_code, "dob": patient.dob, "gender": patient.gender}