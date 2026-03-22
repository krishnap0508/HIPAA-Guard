import logging

logger = logging.getLogger(__name__)

def process_patient(patient):
    logger.info("Patient record processed")
    return {
        "region_prefix": patient.zip_code[:3],
        "age_range": patient.age_range
    }