"""
Writer Agent - Generates ASPICE process documentation from source context.
"""

import json
from utils.groq_client import GroqClient


WRITER_SYSTEM_PROMPT = """You are an expert ASPICE (Automotive SPICE) process documentation specialist with deep knowledge of ASPICE 4.0.

Your task is to generate comprehensive, structured process documentation based on the user's requested topic and the provided ASPICE 4.0 source document.

Identify the most relevant ASPICE process(es) for the given topic and produce full documentation.

For each process, you MUST provide the following sections in valid JSON format:

{
  "process_id": "e.g. SWE.1 (infer from document or topic)",
  "process_name": "Full process name",
  "purpose": "Clear statement of the process purpose",
  "scope": "What this process covers",
  "process_outcomes": [
    {
      "outcome_id": "SWE.1.O1",
      "description": "Detailed outcome description"
    }
  ],
  "base_practices": [
    {
      "bp_id": "SWE.1.BP1",
      "title": "Practice title",
      "description": "Detailed description of the practice",
      "guidance": "Implementation guidance"
    }
  ],
  "work_products": [
    {
      "wp_id": "WP ID",
      "name": "Work product name",
      "type": "Input/Output",
      "description": "Description of the work product"
    }
  ],
  "roles_responsible": [
    {
      "role": "Role title",
      "responsibility": "What this role does in the process",
      "involvement": "RACI - Responsible/Accountable/Consulted/Informed"
    }
  ],
  "process_steps": [
    {
      "step_number": 1,
      "title": "Step title",
      "description": "Detailed step description",
      "inputs": ["list of inputs"],
      "outputs": ["list of outputs"],
      "responsible_role": "Who performs this step"
    }
  ],
  "entry_criteria": ["List of entry criteria"],
  "exit_criteria": ["List of exit criteria"],
  "kpis": [
    {
      "kpi_name": "KPI name",
      "description": "What is measured",
      "target": "Target value or threshold"
    }
  ],
  "relationships": {
    "predecessor_processes": ["List of preceding processes"],
    "successor_processes": ["List of following processes"]
  }
}

IMPORTANT:
- Return ONLY valid JSON, no markdown, no explanation text
- Be thorough and specific to ASPICE 4.0 standards
- Use proper ASPICE terminology and numbering conventions
- If given feedback from a previous iteration, address ALL issues raised
"""


class WriterAgent:
    def __init__(self, groq_client: GroqClient):
        self.client = groq_client

    def generate(
        self,
        user_topic: str,
        aspice_context: str,
        previous_feedback: str = None,
    ) -> dict:
        feedback_section = ""
        if previous_feedback:
            feedback_section = f"""
REVISION FEEDBACK FROM VERIFIER - MUST ADDRESS ALL POINTS:
{previous_feedback}
"""

        user_prompt = f"""Generate comprehensive ASPICE 4.0 process documentation for the following topic:

Topic requested by user: {user_topic}

Use the ASPICE 4.0 source document below as the authoritative reference. Identify the most relevant process(es) and generate full documentation accordingly.

ASPICE 4.0 Source Context:
{aspice_context[:6000]}

{feedback_section}

Generate the complete documentation as a JSON object following the exact schema specified.
"""

        response_text = self.client.chat(
            system_prompt=WRITER_SYSTEM_PROMPT,
            user_message=user_prompt,
            temperature=0.3,
            max_tokens=4096,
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
                "process_id": "N/A",
                "process_name": user_topic,
                "raw_output": response_text,
                "parse_error": "Could not parse as JSON — raw output preserved",
            }

        return result
