"""
Interview logic: question generation via Grok API (OpenAI-compatible),
with Gemini fallback and built-in demo mode.
"""

import os
import json
import time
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


def _call_llm(prompt: str, temperature: float = 0.7) -> str:
    """Call Groq API. Returns raw text, or empty string for demo mode."""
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

    return ""   # Demo mode — built-in question banks used


def generate_questions(interview_id, interview_type, difficulty, num_questions,
                       target_role="Software Engineer", experience="2 years",
                       skills="Python, Data Structures, Algorithms"):
    """Generate questions, save to DB, return list of dicts."""
    import database as db
    from prompts import question_generation_prompt

    raw = _call_llm(question_generation_prompt(
        num_questions, interview_type, target_role, experience, skills, difficulty
    ))

    if raw:
        try:
            questions_data = parse_json_response(raw)
            if not isinstance(questions_data, list):
                raise ValueError
        except Exception:
            questions_data = _demo_questions(interview_type, difficulty, num_questions)
    else:
        questions_data = _demo_questions(interview_type, difficulty, num_questions)

    saved = []
    for i, q in enumerate(questions_data[:num_questions]):
        qid = db.save_question(
            interview_id=interview_id,
            question_text=q.get("question", ""),
            question_type=q.get("type", interview_type.lower()),
            difficulty=difficulty,
            order_num=i + 1,
        )
        saved.append({
            "id":                  qid,
            "question":            q.get("question", ""),
            "type":                q.get("type", interview_type.lower()),
            "difficulty":          difficulty,
            "expected_keywords":   q.get("expected_keywords", []),
            "ideal_answer_points": q.get("ideal_answer_points", []),
            "order_num":           i + 1,
        })
    return saved


def generate_company_questions(company_name, role, difficulty, num_questions=10):
    """Generate company-specific questions."""
    from prompts import company_questions_prompt
    raw = _call_llm(company_questions_prompt(num_questions, company_name, role, difficulty))
    if raw:
        try:
            return parse_json_response(raw)
        except Exception:
            pass
    return _demo_company_questions(company_name, difficulty, num_questions)


# ── Demo question banks ────────────────────────────────────────────────────────

_TECHNICAL = [
    {"question": "Explain the difference between a stack and a queue. When would you use each?",
     "type": "technical", "expected_keywords": ["LIFO","FIFO"],
     "ideal_answer_points": ["LIFO for stack","FIFO for queue","undo/redo","BFS"]},
    {"question": "What is the time complexity of binary search and how does it work?",
     "type": "technical", "expected_keywords": ["O(log n)","sorted","mid"],
     "ideal_answer_points": ["O(log n)","sorted array","divide in half"]},
    {"question": "Describe the four pillars of Object-Oriented Programming.",
     "type": "technical", "expected_keywords": ["encapsulation","inheritance","polymorphism","abstraction"],
     "ideal_answer_points": ["4 pillars","real-world examples"]},
    {"question": "What is a RESTful API? Describe the key HTTP methods.",
     "type": "technical", "expected_keywords": ["REST","GET","POST","PUT","DELETE","stateless"],
     "ideal_answer_points": ["stateless","CRUD","HTTP methods","status codes"]},
    {"question": "Explain database normalisation and the different normal forms.",
     "type": "technical", "expected_keywords": ["1NF","2NF","3NF","redundancy"],
     "ideal_answer_points": ["reduce redundancy","1NF/2NF/3NF definitions"]},
    {"question": "What is the difference between SQL and NoSQL databases?",
     "type": "technical", "expected_keywords": ["relational","schema","scalability"],
     "ideal_answer_points": ["schema","scalability","use cases"]},
    {"question": "Explain recursion with an example.",
     "type": "technical", "expected_keywords": ["base case","recursive call","call stack"],
     "ideal_answer_points": ["base case","recursive case","factorial example"]},
    {"question": "Name and describe three common design patterns.",
     "type": "technical", "expected_keywords": ["singleton","factory","observer"],
     "ideal_answer_points": ["definition","creational/structural/behavioral","3 examples"]},
    {"question": "How does garbage collection work in Python?",
     "type": "technical", "expected_keywords": ["reference counting","gc module","cyclic"],
     "ideal_answer_points": ["reference counting","cycle detector","gc module"]},
    {"question": "Explain the CAP theorem in distributed systems.",
     "type": "technical", "expected_keywords": ["consistency","availability","partition tolerance"],
     "ideal_answer_points": ["3 properties","trade-offs","examples"]},
    {"question": "What is Docker and how does containerisation differ from virtualisation?",
     "type": "technical", "expected_keywords": ["container","image","VM","lightweight"],
     "ideal_answer_points": ["OS-level","lightweight","portability"]},
    {"question": "Describe the MVC architectural pattern.",
     "type": "technical", "expected_keywords": ["model","view","controller"],
     "ideal_answer_points": ["roles","separation of concerns"]},
    {"question": "What is CI/CD and why is it important?",
     "type": "technical", "expected_keywords": ["continuous integration","continuous deployment"],
     "ideal_answer_points": ["definitions","benefits","tools"]},
    {"question": "Explain synchronous vs asynchronous programming.",
     "type": "technical", "expected_keywords": ["blocking","non-blocking","async","await"],
     "ideal_answer_points": ["blocking vs non-blocking","use cases"]},
    {"question": "What are microservices vs monolithic architecture?",
     "type": "technical", "expected_keywords": ["microservices","monolith","scalability"],
     "ideal_answer_points": ["independent deployment","scalability","fault isolation"]},
]

_HR = [
    {"question": "Tell me about yourself and your professional journey.",
     "type": "hr", "expected_keywords": ["experience","skills","goals"],
     "ideal_answer_points": ["structured narrative","relevant experience","future goals"]},
    {"question": "Describe a challenging project and how you overcame obstacles.",
     "type": "behavioral", "expected_keywords": ["challenge","solution","result"],
     "ideal_answer_points": ["STAR method","specific situation","measurable outcome"]},
    {"question": "Where do you see yourself in 5 years?",
     "type": "hr", "expected_keywords": ["growth","goals","learning"],
     "ideal_answer_points": ["aligned with company","realistic goals"]},
    {"question": "Why do you want to work for our company?",
     "type": "hr", "expected_keywords": ["culture","mission","values"],
     "ideal_answer_points": ["company research","alignment","contribution"]},
    {"question": "How do you handle working under pressure or tight deadlines?",
     "type": "behavioral", "expected_keywords": ["prioritize","deadline","stress"],
     "ideal_answer_points": ["specific example","coping strategies","positive outcome"]},
    {"question": "Describe your experience working in a team.",
     "type": "behavioral", "expected_keywords": ["collaboration","communication","team"],
     "ideal_answer_points": ["team dynamics","specific role","contribution"]},
    {"question": "What is your greatest professional strength?",
     "type": "hr", "expected_keywords": ["strength","applied","result"],
     "ideal_answer_points": ["relevant strength","concrete example","impact"]},
    {"question": "Tell me about a time you disagreed with a colleague and resolved it.",
     "type": "behavioral", "expected_keywords": ["conflict","resolution","communication"],
     "ideal_answer_points": ["mature handling","communication","positive resolution"]},
    {"question": "How do you stay updated with latest trends in your field?",
     "type": "hr", "expected_keywords": ["learning","resources","courses"],
     "ideal_answer_points": ["specific sources","continuous learning"]},
    {"question": "What motivates you in your work?",
     "type": "hr", "expected_keywords": ["passion","challenges","growth"],
     "ideal_answer_points": ["intrinsic motivation","alignment with role"]},
]


def _demo_questions(interview_type, difficulty, num_questions):
    pool = (
        _TECHNICAL if interview_type == "Technical"
        else _HR if interview_type == "HR"
        else _TECHNICAL[:8] + _HR[:7]
    )
    random.seed(int(time.time()) // 60)
    sample = random.sample(pool, min(num_questions, len(pool)))
    return sample[:num_questions]


def _demo_company_questions(company, difficulty, num):
    return [
        {"question": f"Why do you want to work at {company}?",
         "category": "behavioral", "difficulty": difficulty,
         "company_specific": True, "tips": "Research company culture and values."},
        {"question": f"What products/services of {company} are you most familiar with?",
         "category": "behavioral", "difficulty": difficulty,
         "company_specific": True, "tips": "Show genuine interest."},
        {"question": "Design a scalable URL shortener system.",
         "category": "system_design", "difficulty": difficulty,
         "company_specific": False, "tips": "Think about CAP theorem and caching."},
        {"question": "Reverse a linked list in-place.",
         "category": "coding", "difficulty": difficulty,
         "company_specific": False, "tips": "Consider iterative and recursive approaches."},
        {"question": "How would you optimise a slow database query?",
         "category": "technical", "difficulty": difficulty,
         "company_specific": False, "tips": "Mention indexes, query plans, caching."},
    ][:num]
