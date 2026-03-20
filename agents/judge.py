"""
LLM-as-Judge Agent - Scores ASPICE documentation quality across multiple dimensions.
"""

import json
from utils.groq_client import GroqClient


JUDGE_SYSTEM_PROMPT = """You are an impartial LLM judge evaluating the quality of ASPICE 4.0 process documentation.

Score the documentation across 6 dimensions, each from 0 to 10.

Return ONLY this JSON structure:

{
  "scores": {
    "completeness": {
      "score": 0-10,
      "rationale": "Why this score"
    },
    "aspice_compliance": {
      "score": 0-10,
      "rationale": "Why this score"
    },
    "clarity_and_readability": {
      "score": 0-10,
      "rationale": "Why this score"
    },
    "technical_accuracy": {
      "score": 0-10,
      "rationale": "Why this score"
    },
    "actionability": {
      "score": 0-10,
      "rationale": "Why this score"
    },
    "traceability": {
      "score": 0-10,
      "rationale": "Why this score"
    }
  },
  "average_score": calculated_average,
  "grade": "A/B/C/D/F",
  "verdict": "APPROVED/NEEDS_REVISION/REJECTED",
  "judge_summary": "Overall assessment of the documentation quality",
  "top_strengths": ["Top 3 strengths"],
  "top_improvements": ["Top 3 areas for improvement"]
}

Scoring rubric:
- 9-10: Exceptional, publication-ready
- 7-8: Good, minor improvements needed
- 5-6: Acceptable, significant improvements needed
- 3-4: Below standard, major revision required
- 0-2: Unacceptable, complete rewrite needed

IMPORTANT:
- Be strict and objective
- Return ONLY valid JSON
- Average score must be mathematically correct
- Grade: A (9-10), B (7-8), C (5-6), D (3-4), F (0-2)
- Verdict: APPROVED (avg >= 7.5), NEEDS_REVISION (avg 5-7.4), REJECTED (avg < 5)
"""


class JudgeAgent:
    def __init__(self, groq_client: GroqClient):
        self.client = groq_client

    def score(
        self,
        user_topic: str,
        draft: dict,
        verification_report: dict,
    ) -> dict:
        draft_str = json.dumps(draft, indent=2) if isinstance(draft, dict) else str(draft)
        verification_str = (
            json.dumps(verification_report, indent=2)
            if isinstance(verification_report, dict)
            else str(verification_report)
        )

        user_prompt = f"""Evaluate the quality of this ASPICE 4.0 process documentation for topic: "{user_topic}"

DOCUMENTATION:
{draft_str[:4000]}

VERIFICATION REPORT (for context):
{verification_str[:2000]}

Score each dimension objectively and provide your verdict.
"""

        response_text = self.client.chat(
            system_prompt=JUDGE_SYSTEM_PROMPT,
            user_message=user_prompt,
            temperature=0.1,
            max_tokens=2000,
        )

        try:
            text = response_text.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            result = json.loads(text)

            scores = result.get("scores", {})
            if scores:
                vals = [v.get("score", 0) for v in scores.values() if isinstance(v, dict)]
                if vals:
                    result["average_score"] = round(sum(vals) / len(vals), 2)

        except json.JSONDecodeError:
            result = {
                "scores": {},
                "average_score": 0,
                "grade": "F",
                "verdict": "REJECTED",
                "raw_output": response_text,
                "parse_error": "Could not parse judge scores as JSON",
            }

        return result
