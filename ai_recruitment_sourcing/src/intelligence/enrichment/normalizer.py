from datetime import datetime

class ProfileNormalizer:
    @staticmethod
    def normalize_seniority(years: float, claimed_seniority: str) -> str:
        """Cross-references years of experience with claimed seniority."""
        if years < 2: return "Junior"
        if 2 <= years < 5: return "Mid"
        if 5 <= years < 10: return "Senior"
        if years >= 10: return "Lead/Executive"
        return claimed_seniority

    @staticmethod
    def calculate_total_tenure(experience_list: list) -> float:
        # Logic to parse dates and sum months, converting to years
        # Simplification for this iteration:
        return sum([exp.get('duration_years', 0) for exp in experience_list])