"""
Orchestrator Agent - Coordinates all agents in the ASPICE documentation pipeline.
"""

import json
from typing import Optional
from agents.writer import WriterAgent
from agents.verifier import VerificationAgent
from agents.judge import JudgeAgent
from utils.groq_client import GroqClient


class OrchestratorAgent:
    """
    Master coordinator that manages the full ASPICE documentation pipeline:
    Writer → Verifier → Judge → (optional re-write loop)
    """

    def __init__(self, groq_client: GroqClient, max_iterations: int = 2):
        self.groq_client = groq_client
        self.max_iterations = max_iterations
        self.writer = WriterAgent(groq_client)
        self.verifier = VerificationAgent(groq_client)
        self.judge = JudgeAgent(groq_client)

    def run(
        self,
        user_topic: str,
        aspice_context: str,
        callback=None,
    ) -> dict:
        """
        Run the full multi-agent pipeline for a user-specified topic.

        Args:
            user_topic: Free-text topic the user typed (e.g. "Software Requirements Analysis")
            aspice_context: Raw text extracted from ASPICE document
            callback: Optional callable(stage, message) for streaming UI updates

        Returns:
            dict with keys: writer_output, verification_report, judge_scores, final_output, iterations
        """

        def emit(stage: str, msg: str):
            if callback:
                callback(stage, msg)

        results = {
            "user_topic": user_topic,
            "iterations": [],
            "final_output": None,
            "verification_report": None,
            "judge_scores": None,
        }

        current_draft = None
        verification_feedback = None

        for iteration in range(1, self.max_iterations + 1):
            emit("orchestrator", f"🔄 Starting iteration {iteration}/{self.max_iterations}")

            # ── STEP 1: Writer Agent ──────────────────────────────────────────
            emit("writer", f"✍️ Writer Agent generating documentation for **{user_topic}**...")
            writer_output = self.writer.generate(
                user_topic=user_topic,
                aspice_context=aspice_context,
                previous_feedback=verification_feedback,
            )
            emit("writer", "✅ Writer Agent completed draft.")
            current_draft = writer_output

            # ── STEP 2: Verification Agent ────────────────────────────────────
            emit("verifier", "🔍 Verification Agent validating the draft...")
            verification_result = self.verifier.verify(
                user_topic=user_topic,
                draft=current_draft,
                aspice_context=aspice_context,
            )
            emit("verifier", "✅ Verification Agent completed review.")

            # ── STEP 3: Judge Agent ───────────────────────────────────────────
            emit("judge", "⚖️ LLM Judge scoring the output...")
            judge_result = self.judge.score(
                user_topic=user_topic,
                draft=current_draft,
                verification_report=verification_result,
            )
            emit("judge", "✅ Judge Agent completed scoring.")

            iteration_data = {
                "iteration": iteration,
                "writer_output": current_draft,
                "verification_report": verification_result,
                "judge_scores": judge_result,
            }
            results["iterations"].append(iteration_data)

            avg_score = judge_result.get("average_score", 0)
            emit("orchestrator", f"📊 Iteration {iteration} — Average Judge Score: **{avg_score:.1f}/10**")

            if avg_score >= 7.5:
                emit("orchestrator", f"🎯 Quality threshold reached ({avg_score:.1f}/10). Pipeline complete!")
                break
            elif iteration < self.max_iterations:
                verification_feedback = verification_result.get("feedback_for_writer", "")
                emit("orchestrator", "🔁 Score below threshold. Sending feedback back to Writer for revision...")

        results["final_output"] = current_draft
        results["verification_report"] = verification_result
        results["judge_scores"] = judge_result

        emit("orchestrator", "🏁 Orchestrator pipeline finished!")
        return results
