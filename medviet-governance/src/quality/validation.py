# src/quality/validation.py
import re

import pandas as pd

try:
    import great_expectations as gx
    from great_expectations.core.expectation_suite import ExpectationSuite
except ImportError:
    gx = None
    ExpectationSuite = object

def build_patient_expectation_suite() -> ExpectationSuite:
    """
    Tạo expectation suite cho anonymized patient data.
    """
    if gx is None:
        raise RuntimeError("great_expectations is not installed")

    from great_expectations.expectations import (
        ExpectColumnValueLengthsToBeBetween,
        ExpectColumnValuesToBeBetween,
        ExpectColumnValuesToBeInSet,
        ExpectColumnValuesToBeUnique,
        ExpectColumnValuesToMatchRegex,
        ExpectColumnValuesToNotBeNull,
    )

    context = gx.get_context()
    suite = ExpectationSuite(name="patient_data_suite")

    suite.add_expectation(ExpectColumnValuesToNotBeNull(column="patient_id"))
    suite.add_expectation(
        ExpectColumnValueLengthsToBeBetween(column="cccd", min_value=11, max_value=12)
    )
    suite.add_expectation(
        ExpectColumnValuesToBeBetween(
            column="ket_qua_xet_nghiem", min_value=0, max_value=50
        )
    )
    suite.add_expectation(
        ExpectColumnValuesToBeInSet(
            column="benh",
            value_set=["Tiểu đường", "Huyết áp cao", "Tim mạch", "Khỏe mạnh"],
        )
    )
    suite.add_expectation(
        ExpectColumnValuesToMatchRegex(
            column="email", regex=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        )
    )
    suite.add_expectation(ExpectColumnValuesToBeUnique(column="patient_id"))

    context.suites.add_or_update(suite)
    return suite


def validate_anonymized_data(filepath: str) -> dict:
    """
    Validate anonymized data.
    Trả về dict: {"success": bool, "failed_checks": list, "stats": dict}
    """
    df = pd.read_csv(filepath)
    results = {
        "success": True,
        "failed_checks": [],
        "stats": {
            "total_rows": len(df),
            "columns": list(df.columns)
        }
    }

    def fail(message: str) -> None:
        results["success"] = False
        results["failed_checks"].append(message)

    required_columns = ["patient_id", "cccd", "so_dien_thoai", "email", "benh"]
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        fail(f"Missing required columns: {missing_columns}")
        return results

    cccd_values = df["cccd"].astype(str)
    if not cccd_values.str.match(r"^(?:\d{12}|\*+|[a-f0-9]{64})$").all():
        fail("Column cccd contains invalid anonymized values")

    phone_values = df["so_dien_thoai"].astype(str)
    if not phone_values.str.match(r"^(?:0?[35789]\d{8}|\*+|[a-f0-9]{64})$").all():
        fail("Column so_dien_thoai contains invalid anonymized values")

    email_values = df["email"].astype(str)
    if not email_values.str.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$").all():
        fail("Column email contains invalid values")

    null_columns = [
        col for col in required_columns if df[col].isnull().any()
    ]
    if null_columns:
        fail(f"Null values found in required columns: {null_columns}")

    if df["patient_id"].duplicated().any():
        fail("Duplicate patient_id values found")

    raw_path = "data/raw/patients_raw.csv"
    try:
        original_rows = len(pd.read_csv(raw_path))
        results["stats"]["original_rows"] = original_rows
        if len(df) != original_rows:
            fail(f"Row count mismatch: anonymized={len(df)}, original={original_rows}")
    except FileNotFoundError:
        results["stats"]["original_rows"] = None

    pii_like_patterns = {
        "cccd": re.compile(r"(?<!\d)\d{12}(?!\d)"),
        "phone": re.compile(r"(?<!\d)0[35789]\d{8}(?!\d)"),
    }
    results["stats"]["pii_pattern_counts"] = {
        name: sum(bool(pattern.search(str(value))) for value in df.astype(str).to_numpy().ravel())
        for name, pattern in pii_like_patterns.items()
    }

    return results
