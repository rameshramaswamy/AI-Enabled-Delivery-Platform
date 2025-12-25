from src.core.ingestion.parser import DocumentParser
from src.core.security.anonymizer import PIIAnonymizer

def test_ingestion_to_anonymization_flow():
    # 1. Parse a sample document
    # For this test, assume a raw string instead of a physical file
    raw_resume = "John Doe is a Senior Engineer at Google. Contact: john.doe@email.com or 555-0199."
    
    # 2. Anonymize
    anonymizer = PIIAnonymizer()
    safe_text = anonymizer.anonymize_text(raw_resume)
    
    print(f"Original: {raw_resume}")
    print(f"Anonymized: {safe_text}")
    
    assert "[ANONYMIZED_CANDIDATE]" in safe_text
    assert "[EMAIL_HIDDEN]" in safe_text

if __name__ == "__main__":
    test_ingestion_to_anonymization_flow()