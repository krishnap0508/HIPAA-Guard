import logging

logger = logging.getLogger(__name__)

def process_patient(patient):
    logger.info(f"Processed patient_id: {patient.id}")
    return {"status": "ok"}