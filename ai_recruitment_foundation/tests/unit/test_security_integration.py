import pytest
from src.core.security.encryption.encryption import EncryptionManager

def test_encryption_decryption_cycle():
    manager = EncryptionManager()
    sensitive_url = "s3://private-bucket/resumes/john_doe_cv.pdf"
    
    # Encrypt
    encrypted = manager.encrypt_data(sensitive_url)
    assert encrypted != sensitive_url
    
    # Decrypt
    decrypted = manager.decrypt_data(encrypted)
    assert decrypted == sensitive_url

def test_anonymization_integrity():
    from src.core.security.anonymizer import PIIAnonymizer
    anon = PIIAnonymizer()
    text = "My name is Alice and my phone is 555-1234"
    result = anon.anonymize_text(text)
    
    assert "Alice" not in result
    assert "555-1234" not in result
    assert "[ANONYMIZED_CANDIDATE]" in result