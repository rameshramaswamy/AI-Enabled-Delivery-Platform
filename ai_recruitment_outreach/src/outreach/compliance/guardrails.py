import re

class OutreachGuardrails:
    FORBIDDEN_PATTERNS = [
        r"guarantee an offer", 
        r"will definitely hire", 
        r"\$\d{3,},000" # Block specific salary mentions if not in JD
    ]

    def verify_draft(self, body: str) -> bool:
        """Returns False if the draft violates enterprise safety rules."""
        for pattern in self.FORBIDDEN_PATTERNS:
            if re.search(pattern, body, re.IGNORECASE):
                return False
        return True