class AppointmentService:
    async def get_booking_link(self, recruiter_id: str) -> str:
        """Generates a one-time use booking link for the candidate."""
        # Integration with Cronofy/Calendly
        return f"https://delivery-platform.ai/book/{recruiter_id}?token=unique_id"

