"""
Verification Agent - Validates ASPICE process documentation for completeness and correctness.
"""

import json
from utils.groq_client import GroqClient


VERIFIER_SYSTEM_PROMPT = """You are a strict ASPICE 4.0 compliance auditor and quality assurance expert.

Your task is to verify generated ASPICE process documentation against ASPICE 4.0 standards.

You must evaluate the documentation and return a structured verification report in JSON:

{
  "is_compliant": true/false,
  "overall_quality": "PASS/FAIL/PARTIAL",
  "completeness_checks": {
    "has_purpose": true/false,
    "has_outcomes": true/false,
    "has_base_practices": true/false,
    "has_work_products": true/false,
    "has_roles": true/false,
    "has_process_steps": true/false,
    "has_entry_exit_criteria": true/false,
    "has_kpis": true/false
  },
  "issues_found": [
    {
      "severity": "CRITICAL/MAJOR/MINOR",
      "section": "Which section",
      "issue": "Description of the issue",
      "recommendation": "How to fix it"
    }
  ],
  "strengths": ["List of what was done well"],
  "aspice_alignment": {
    "terminology_correct": true/false,
    "numbering_convention_correct": true/false,
    "outcomes_traceable": true/false,
    "bp_to_outcome_mapping": true/false
  },
  "feedback_for_writer": "Consolidated actionable feedback for the writer to improve the documentation. Be specific and constructive.",
  "summary": "Overall summary of the verification findings"
}

IMPORTANT:
- Return ONLY valid JSON, no markdown
- Be thorough and precise in your ASPICE 4.0 compliance checks
- CRITICAL issues must be clearly flagged
- Feedback for writer must be actionable and specific
"""


class VerificationAgent:
    def __init__(self, groq_client: GroqClient):
        self.client = groq_client

    def verify(
        self,
        user_topic: str,
        draft: dict,
        aspice_context: str,
    ) -> dict:
        draft_str = json.dumps(draft, indent=2) if isinstance(draft, dict) else str(draft)

        user_prompt = f"""Verify the following ASPICE 4.0 process documentation for the topic: "{user_topic}"

GENERATED DOCUMENTATION TO VERIFY:
{draft_str[:5000]}

ASPICE 4.0 REFERENCE SOURCE (for cross-checking):
{aspice_context[:3000]}

Perform a thorough ASPICE 4.0 compliance check and return your verification report as JSON.
"""

        response_text = self.client.chat(
            system_prompt=VERIFIER_SYSTEM_PROMPT,
            user_message=user_prompt,
            temperature=0.2,
            max_tokens=3000,
        )

        try:
            text = response_text.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            result = json.loads(text)
        except json.JSONDecodeError:
            result = {
                "is_compliant": False,
                "overall_quality": "UNKNOWN",
                "raw_output": response_text,
                "parse_error": "Could not parse verification report as JSON",
                "feedback_for_writer": "Re-run verification — parsing failed.",
            }

        return result
