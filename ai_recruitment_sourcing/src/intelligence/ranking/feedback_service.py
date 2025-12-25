class FeedbackEngine:
    async def record_feedback(self, job_id: str, candidate_id: str, feedback_type: str, reason: str):
        """
        feedback_type: 'ignore', 'shortlist', 'reject'
        Updates a local weights table so the Scorer can adjust.
        """
        # Logic to store feedback in Postgres
        # If 'reject' because of 'salary', the Scorer will increase the weight of Salary Fit for this job.
        await self.db.update_job_preference_weights(job_id, reason)