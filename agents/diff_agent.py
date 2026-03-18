import json
import google.generativeai as genai
from config import GEMINI_API_KEY, GEMINI_MODEL_PRO

class DiffAgent:
    def __init__(self):
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel(GEMINI_MODEL_PRO)

    def run(self, competitor_name: str, new_data: dict, diff: dict):
        print(f"[DiffAgent] Analyzing changes for {competitor_name}...")
        
        if diff.get("is_first_run"):
            return {
                "competitor_name": competitor_name,
                "urgency": "low",
                "headline_change": "Initial Monitoring",
                "recommended_action": "No action needed yet. Base data established.",
                "full_summary": f"This is the first time {competitor_name} has been monitored. A baseline snapshot has been created for future comparisons.",
                "raw_diff": diff
            }

        try:
            prompt = f"""
            Analyze the following competitive intelligence diff for '{competitor_name}'.
            The diff shows what changed since the last snapshot.

            DIFF DATA:
            {json.dumps(diff, indent=2)}

            Produce a strategic analysis in JSON format with these fields:
            - headline_change: one sentence describing the most important change
            - urgency: "high", "medium", or "low" based on how significant the changes are
            - recommended_action: what our marketing team should do in response
            - full_summary: a 3-5 sentence paragraph explaining all changes in plain English

            Return ONLY a valid JSON object.
            """

            response = self.model.generate_content(prompt)
            clean_response = response.text.replace("```json", "").replace("```", "").strip()
            analysis = json.loads(clean_response)

            return {
                "competitor_name": competitor_name,
                "urgency": analysis.get("urgency", "low"),
                "headline_change": analysis.get("headline_change", "No major changes."),
                "recommended_action": analysis.get("recommended_action", "Continue monitoring."),
                "full_summary": analysis.get("full_summary", "Snapshot compared with no significant changes detected."),
                "raw_diff": diff
            }

        except Exception as e:
            print(f"[DiffAgent] Error analyzing diff: {str(e)}")
            return {
                "competitor_name": competitor_name,
                "urgency": "low",
                "headline_change": "Error analyzing changes",
                "recommended_action": "Manual review required.",
                "full_summary": f"An error occurred while analyzing the diff for {competitor_name}.",
                "raw_diff": diff
            }

if __name__ == "__main__":
    agent = DiffAgent()
