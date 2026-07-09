"""
AI evaluation module — uses OpenAI client directly (no LangChain).
Supports Grok (primary) and Gemini (fallback).
"""

import os
import json
import random
from utils import parse_json_response

# Support both local .env and Streamlit Cloud secrets
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def _get_secret(key, default=""):
    try:
        import streamlit as st
        return st.secrets.get(key, os.getenv(key, default))
    except Exception:
        return os.getenv(key, default)


def _call_llm(prompt: str, temperature: float = 0.3) -> str:
    """Call Groq API. Returns raw text or empty string for demo mode."""
    groq_key = _get_secret("GROQ_API_KEY", "")

    if groq_key and groq_key != "your_groq_api_key_here":
        try:
            from openai import OpenAI
            client = OpenAI(
                api_key=groq_key,
                base_url="https://api.groq.com/openai/v1",
            )
            resp = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
            return resp.choices[0].message.content
        except Exception as e:
            print(f"[Groq error] {e}")

    return ""


def evaluate_answer(question: dict, answer_text: str,
                    interview_id: int, user_id: int) -> dict:
    """Evaluate a single answer, save score to DB, return evaluation dict."""
    import database as db
    from prompts import evaluation_prompt

    if not answer_text or len(answer_text.strip()) < 5:
        result = _empty_evaluation()
    else:
        raw = _call_llm(evaluation_prompt(
            question=question["question"],
            question_type=question.get("type", "technical"),
            difficulty=question.get("difficulty", "Intermediate"),
            answer=answer_text,
            expected_points=json.dumps(question.get("ideal_answer_points", [])),
        ))
        if raw:
            try:
                result = parse_json_response(raw)
            except Exception:
                result = _demo_evaluation(answer_text)
        else:
            result = _demo_evaluation(answer_text)

    scores = {
        "overall":       float(result.get("overall_score", 0)),
        "technical":     float(result.get("technical_score", 0)),
        "communication": float(result.get("communication_score", 0)),
        "confidence":    float(result.get("confidence_score", 0)),
        "grammar":       float(result.get("grammar_score", 0)),
        "accuracy":      float(result.get("technical_score", 0)),
    }
    feedback    = result.get("feedback", "")
    suggestions = result.get("suggestions", [])

    db.save_score(
        interview_id=interview_id,
        question_id=question["id"],
        user_id=user_id,
        scores=scores,
        feedback=feedback,
        suggestions=suggestions,
    )

    return {
        "scores":      scores,
        "feedback":    feedback,
        "strengths":   result.get("strengths", []),
        "improvements":result.get("improvements", []),
        "suggestions": suggestions,
    }


def generate_final_report(interview_id: int, user_id: int) -> dict:
    """Aggregate scores and generate final AI report."""
    import database as db
    from prompts import final_report_prompt

    interview = db.get_interview(interview_id)
    scores    = db.get_interview_scores(interview_id)
    questions = db.get_interview_questions(interview_id)

    if not scores:
        return {}

    def avg(key):
        vals = [s.get(key, 0) for s in scores]
        return round(sum(vals) / len(vals), 2) if vals else 0

    agg = {
        "overall_score":       avg("overall_score"),
        "technical_score":     avg("technical_score"),
        "communication_score": avg("communication_score"),
        "confidence_score":    avg("confidence_score"),
        "grammar_score":       avg("grammar_score"),
    }

    q_summary = "\n".join(
        f"Q{i+1}: {q['question_text'][:80]}… | Score: {s['overall_score']}/10"
        for i, (q, s) in enumerate(zip(questions, scores))
    )

    raw = _call_llm(final_report_prompt(
        interview_type=interview["interview_type"],
        difficulty=interview["difficulty"],
        num_questions=len(questions),
        overall_score=agg["overall_score"],
        technical_score=agg["technical_score"],
        communication_score=agg["communication_score"],
        confidence_score=agg["confidence_score"],
        grammar_score=agg["grammar_score"],
        question_results=q_summary,
    ), temperature=0.5)

    if raw:
        try:
            ai_report = parse_json_response(raw)
        except Exception:
            ai_report = _demo_final_report(agg)
    else:
        ai_report = _demo_final_report(agg)

    report_data = {
        **agg,
        "hr_score":          agg["communication_score"],
        "problem_solving":   round((agg["technical_score"] + agg["overall_score"]) / 2, 2),
        "confidence":        agg["confidence_score"],
        "strengths":         ai_report.get("strengths", []),
        "weaknesses":        ai_report.get("weaknesses", []),
        "improvement_plan":  ai_report.get("improvement_plan", ""),
        "summary":           ai_report.get("executive_summary", ""),
        "recommended_resources": ai_report.get("recommended_resources", []),
        "next_steps":        ai_report.get("next_steps", []),
        "estimated_readiness": ai_report.get("estimated_readiness", "needs improvement"),
        "motivational_message": ai_report.get("motivational_message", "Keep practising!"),
    }

    import database as db
    db.save_report(interview_id, user_id, report_data)
    db.update_interview_status(interview_id, "completed", agg["overall_score"])
    _check_achievements(user_id, agg["overall_score"])

    return report_data


def analyse_resume(resume_text: str, target_role: str) -> dict:
    from prompts import resume_analysis_prompt
    raw = _call_llm(resume_analysis_prompt(target_role, resume_text), temperature=0.3)
    if raw:
        try:
            return parse_json_response(raw)
        except Exception:
            pass
    return _demo_resume_analysis()


def chat_with_ai(messages: list, user_message: str) -> str:
    """Chat assistant — Groq powered, full history context."""
    from prompts import CHAT_SYSTEM_PROMPT
    groq_key = _get_secret("GROQ_API_KEY", "")

    if groq_key and groq_key != "your_groq_api_key_here":
        try:
            from openai import OpenAI
            client = OpenAI(
                api_key=groq_key,
                base_url="https://api.groq.com/openai/v1",
            )
            msgs = [{"role": "system", "content": CHAT_SYSTEM_PROMPT}]
            for m in messages[-8:]:
                msgs.append({"role": m["role"], "content": m["content"]})
            msgs.append({"role": "user", "content": user_message})

            resp = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=msgs,
                temperature=0.7,
            )
            return resp.choices[0].message.content
        except Exception as e:
            return f"Groq error: {e}"

    # Demo mode response
    demo_responses = {
        "star":        "**STAR Method:** Situation → Task → Action → Result. Always structure behavioral answers this way.",
        "big o":       "**Big O Notation** measures algorithm efficiency. O(1)=constant, O(log n)=binary search, O(n)=linear, O(n²)=nested loops.",
        "system":      "**System Design Tips:** Start with requirements → estimate scale → design components → discuss trade-offs.",
        "salary":      "**Salary Tips:** Research market rates, give a range, anchor high, and emphasize your value.",
        "python":      "**Python Interview Tips:** Focus on list comprehensions, generators, decorators, context managers, and OOP.",
        "weakness":    "**Weakness Answer:** Choose a real weakness, show self-awareness, and explain steps you're taking to improve.",
    }
    lower = user_message.lower()
    for key, resp in demo_responses.items():
        if key in lower:
            return resp + "\n\n*Running in demo mode. Add your API key in .env for full AI responses.*"

    return (
        "I'm running in **demo mode**. Add your Grok or Gemini API key to the `.env` file "
        "for full AI-powered coaching.\n\n"
        "**Quick tip:** Always research the company before your interview, use the STAR method "
        "for behavioral questions, and practice coding problems daily on LeetCode!"
    )


# ── Demo / fallback helpers ────────────────────────────────────────────────────

def _demo_evaluation(answer: str) -> dict:
    word_count = len(answer.split())
    base       = min(9.5, max(2.0, word_count / 10))
    clamp      = lambda v: round(min(10, max(1, v)), 1)
    noise      = lambda: random.uniform(-1.2, 1.5)

    overall = clamp(base + noise())
    feedbacks = [
        "Good attempt! Try to elaborate with concrete examples.",
        "You covered the basics well. Adding technical depth would strengthen your answer.",
        "Clear and structured. Consider mentioning trade-offs next time.",
        "Solid response. Use the STAR method for even more impact.",
        "Good foundation shown. Practice explaining concepts more concisely.",
    ]
    return {
        "overall_score":       overall,
        "technical_score":     clamp(base + noise()),
        "communication_score": clamp(base * 0.9 + noise()),
        "confidence_score":    clamp(base * 0.85 + noise()),
        "grammar_score":       clamp(base * 0.95 + noise()),
        "feedback":            random.choice(feedbacks),
        "strengths":           ["Clear communication", "Structured response"],
        "improvements":        ["Add more examples", "Be more specific"],
        "suggestions":         ["Practice daily coding", "Review system design concepts"],
    }


def _empty_evaluation() -> dict:
    return {
        "overall_score": 0, "technical_score": 0, "communication_score": 0,
        "confidence_score": 0, "grammar_score": 0,
        "feedback": "No answer provided for this question.",
        "strengths": [], "improvements": ["Always attempt every question"],
        "suggestions": ["Even a partial answer is better than none."],
    }


def _demo_final_report(agg: dict) -> dict:
    score = agg["overall_score"]
    return {
        "executive_summary": (
            f"The candidate achieved an overall score of {score:.1f}/10. "
            "Performance shows good potential with targeted areas for improvement."
        ),
        "strengths": [
            "Good communication skills",
            "Structured responses",
            "Basic technical knowledge demonstrated",
            "Professional approach",
        ],
        "weaknesses": [
            "Needs deeper technical understanding",
            "Should use more concrete real-world examples",
            "Time management during answers can improve",
        ],
        "improvement_plan": (
            "Focus on strengthening core CS fundamentals through daily practice. "
            "Implement 2-3 LeetCode problems daily and study system design patterns. "
            "Record yourself answering questions to improve communication clarity."
        ),
        "recommended_resources": [
            {"title": "Cracking the Coding Interview", "type": "book",
             "description": "Essential for technical interview prep"},
            {"title": "LeetCode", "type": "website",
             "description": "Daily coding practice platform"},
            {"title": "System Design Primer (GitHub)", "type": "website",
             "description": "Free system design resource"},
        ],
        "next_steps": [
            "Solve 3 coding problems daily on LeetCode",
            "Complete one system design mock interview per week",
            "Record and review your answers",
        ],
        "estimated_readiness": (
            "needs improvement" if score < 5
            else "almost ready" if score < 7
            else "ready"
        ),
        "motivational_message": (
            "Every expert was once a beginner. Keep pushing — you're on the right track!"
        ),
    }


def _demo_resume_analysis() -> dict:
    return {
        "overall_score": 72, "ats_score": 68,
        "skills_found":  ["Python", "SQL", "Communication", "Problem Solving"],
        "missing_skills":["Docker", "Kubernetes", "Cloud (AWS/GCP/Azure)"],
        "strengths":     ["Clear formatting", "Good skills section"],
        "improvements":  ["Add quantifiable achievements", "Include certifications"],
        "summary":       "Solid resume with room for improvement. ATS score is moderate.",
        "formatting_tips":["Use bullet points consistently", "Keep to 1 page for <5 yrs exp"],
        "keywords_to_add":["agile", "microservices", "CI/CD", "REST API"],
    }


def _check_achievements(user_id: int, score: float):
    import database as db
    stats = db.get_user_stats(user_id)
    total = stats["total_interviews"]
    if total >= 1:
        db.add_achievement(user_id, "First Interview",  "Completed your first mock interview!", "🎯")
    if total >= 5:
        db.add_achievement(user_id, "Interview Warrior","Completed 5 mock interviews!", "⚔️")
    if total >= 10:
        db.add_achievement(user_id, "Interview Master", "Completed 10 mock interviews!", "🏆")
    if score >= 9:
        db.add_achievement(user_id, "Perfect Score",    "Scored 9+ in an interview!", "🌟")
    if score >= 7:
        db.add_achievement(user_id, "High Performer",   "Scored 7+ in an interview!", "🚀")
