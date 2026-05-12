# src/api/main.py
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException
import pandas as pd
from src.access.rbac import get_current_user, require_permission
from src.pii.anonymizer import MedVietAnonymizer

app = FastAPI(title="MedViet Data API", version="1.0.0")
anonymizer = MedVietAnonymizer()
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "patients_raw.csv"

# --- ENDPOINT 1 ---
@app.get("/api/patients/raw")
@require_permission(resource="patient_data", action="read")
async def get_raw_patients(
    current_user: dict = Depends(get_current_user)
):
    """
    Trả về raw patient data (chỉ admin được phép).
    Load từ data/raw/patients_raw.csv
    Trả về 10 records đầu tiên dưới dạng JSON.
    """
    df = _load_patients()
    return {"records": df.head(10).to_dict(orient="records")}

# --- ENDPOINT 2 ---
@app.get("/api/patients/anonymized")
@require_permission(resource="training_data", action="read")
async def get_anonymized_patients(
    current_user: dict = Depends(get_current_user)
):
    """
    Trả về anonymized data (ml_engineer và admin được phép).
    Load raw data → anonymize → trả về JSON.
    """
    df = _load_patients()
    df_anon = anonymizer.anonymize_dataframe(df.head(10))
    return {"records": df_anon.to_dict(orient="records")}

# --- ENDPOINT 3 ---
@app.get("/api/metrics/aggregated")
@require_permission(resource="aggregated_metrics", action="read")
async def get_aggregated_metrics(
    current_user: dict = Depends(get_current_user)
):
    """
    Trả về aggregated metrics (data_analyst, ml_engineer, admin).
    Ví dụ: số bệnh nhân theo từng loại bệnh (không có PII).
    """
    df = _load_patients()
    patients_by_condition = df["benh"].value_counts().to_dict()
    avg_lab_by_condition = (
        df.groupby("benh")["ket_qua_xet_nghiem"].mean().round(2).to_dict()
    )
    return {
        "total_patients": int(len(df)),
        "patients_by_condition": patients_by_condition,
        "avg_lab_result_by_condition": avg_lab_by_condition,
    }

# --- ENDPOINT 4 ---
@app.delete("/api/patients/{patient_id}")
@require_permission(resource="patient_data", action="delete")
async def delete_patient(
    patient_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Chỉ admin được xóa. Các role khác nhận 403.
    """
    df = _load_patients()
    if patient_id not in set(df["patient_id"].astype(str)):
        raise HTTPException(status_code=404, detail="Patient not found")
    return {
        "status": "deleted",
        "patient_id": patient_id,
        "note": "Demo endpoint; no file mutation performed.",
    }

@app.get("/health")
async def health():
    return {"status": "ok", "service": "MedViet Data API"}


def _load_patients() -> pd.DataFrame:
    if not RAW_DATA_PATH.exists():
        raise HTTPException(status_code=500, detail="Raw patient dataset not found")
    return pd.read_csv(RAW_DATA_PATH)
