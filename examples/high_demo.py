def build_patient_summary(patient):
    return {
        "zip": patient.zip_code,
        "dob": patient.dob,
        "gender": patient.gender
    }