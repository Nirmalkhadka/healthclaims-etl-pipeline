CREATE TABLE IF NOT EXISTS claims (
    claim_id TEXT,
    patient_id TEXT,
    provider_id TEXT,
    claim_date TEXT,
    service_date TEXT,
    "diagnosis_code (ICD-10)" TEXT,
    "procedure_code (CPT)" TEXT,
    billed_amount REAL,
    allowed_amount REAL,
    paid_amount REAL,
    "claim_status (pending/approved/denied/processing)" TEXT,
    processing_time_days INTEGER,
    payer_id TEXT,
    sla_breach INTEGER,
    load_timestamp TEXT
);

CREATE TABLE IF NOT EXISTS rejected_claims (
    claim_id TEXT,
    patient_id TEXT,
    provider_id TEXT,
    claim_date TEXT,
    service_date TEXT,
    "diagnosis_code (ICD-10)" TEXT,
    "procedure_code (CPT)" TEXT,
    billed_amount REAL,
    allowed_amount REAL,
    paid_amount REAL,
    "claim_status (pending/approved/denied/processing)" TEXT,
    processing_time_days INTEGER,
    payer_id TEXT,
    rejection_reason TEXT,
    load_timestamp TEXT
);
