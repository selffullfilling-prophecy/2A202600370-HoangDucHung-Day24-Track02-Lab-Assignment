import pandas as pd

from src.encryption.vault import SimpleVault
from src.quality.validation import validate_anonymized_data


def test_vault_encrypt_decrypt_round_trip(tmp_path):
    vault = SimpleVault(master_key_path=str(tmp_path / ".vault_key"))
    plaintext = "Nguyen Van A - CCCD: 012345678901"

    encrypted = vault.encrypt_data(plaintext)

    assert encrypted["algorithm"] == "AES-256-GCM"
    assert encrypted["ciphertext"] != plaintext
    assert vault.decrypt_data(encrypted) == plaintext


def test_validate_anonymized_data_success(tmp_path):
    df = pd.read_csv("data/processed/patients_anonymized.csv")
    output = tmp_path / "patients_anonymized.csv"
    df.to_csv(output, index=False)

    result = validate_anonymized_data(str(output))

    assert result["success"] is True
    assert result["failed_checks"] == []
