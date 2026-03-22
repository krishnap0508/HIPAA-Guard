def send_patient_event(patient):
    return {
        "zip": patient.zip_code,
        "age_range": patient.age_range,
        "diagnosis_group": patient.diagnosis_group
    }