from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

class PIIAnonymizer:
    def __init__(self):
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()
        self.allow_list = ["Python", "Java", "AWS", "Docker", "SQL", "React", "Amazon", "Google"]

    def anonymize_text(self, text: str):
        results = self.analyzer.analyze(
            text=text, 
            language='en', 
            entities=["PERSON", "PHONE_NUMBER", "EMAIL_ADDRESS", "LOCATION"],
            allow_list=self.allow_list
        )
        
        # Only mask if confidence is > 0.6 to avoid over-masking skills
        filtered_results = [r for r in results if r.score > 0.6]
        
        return self.anonymizer.anonymize(
            text=text,
            analyzer_results=filtered_results
        ).text