"""
Prompt templates for AI Mock Interview Agent.
Plain string templates — no LangChain dependency.
"""

def question_generation_prompt(num_questions, interview_type, target_role,
                                experience, skills, difficulty):
    return f"""You are an expert technical interviewer at a top-tier tech company.

Generate exactly {num_questions} interview questions for a {interview_type} interview.

Candidate Profile:
- Target Role: {target_role}
- Experience Level: {experience}
- Skills: {skills}
- Difficulty: {difficulty}

Requirements:
- Questions must be relevant, practical, and progressively challenging.
- For Technical interviews: focus on coding, system design, algorithms, and domain knowledge.
- For HR interviews: focus on behavioral, situational, and soft skills.
- For Mixed interviews: blend both types evenly.

Return ONLY a JSON array, no extra text:
[
  {{
    "question": "question text here",
    "type": "technical|hr|behavioral|coding|system_design",
    "expected_keywords": ["keyword1", "keyword2"],
    "ideal_answer_points": ["point1", "point2", "point3"]
  }}
]"""


def evaluation_prompt(question, question_type, difficulty, answer, expected_points):
    return f"""You are an expert AI interview evaluator. Evaluate the candidate's answer strictly and fairly.

Question: {question}
Question Type: {question_type}
Difficulty: {difficulty}
Candidate's Answer: {answer}
Expected Key Points: {expected_points}

Evaluate on these dimensions (score 0-10 each):
1. Technical Accuracy
2. Communication
3. Confidence
4. Grammar
5. Overall Score

Return ONLY valid JSON, no extra text:
{{
  "technical_score": <0-10>,
  "communication_score": <0-10>,
  "confidence_score": <0-10>,
  "grammar_score": <0-10>,
  "overall_score": <0-10>,
  "feedback": "Detailed 2-3 sentence feedback.",
  "strengths": ["strength1", "strength2"],
  "improvements": ["improvement1", "improvement2"],
  "suggestions": ["actionable suggestion 1", "actionable suggestion 2"]
}}"""


def final_report_prompt(interview_type, difficulty, num_questions,
                         overall_score, technical_score, communication_score,
                         confidence_score, grammar_score, question_results):
    return f"""You are a senior career coach and interview performance analyst.

Interview Type: {interview_type}
Difficulty: {difficulty}
Total Questions: {num_questions}

Scores:
- Overall: {overall_score}/10
- Technical: {technical_score}/10
- Communication: {communication_score}/10
- Confidence: {confidence_score}/10
- Grammar: {grammar_score}/10

Question Results:
{question_results}

Return ONLY valid JSON:
{{
  "executive_summary": "2-3 sentence overall performance summary",
  "strengths": ["strength 1", "strength 2", "strength 3"],
  "weaknesses": ["weakness 1", "weakness 2"],
  "improvement_plan": "Detailed 3-4 sentence actionable plan",
  "recommended_resources": [
    {{"title": "Resource Name", "type": "book|course|website", "description": "why helpful"}}
  ],
  "next_steps": ["step 1", "step 2", "step 3"],
  "estimated_readiness": "not ready|needs improvement|almost ready|ready",
  "motivational_message": "Encouraging closing message"
}}"""


def resume_analysis_prompt(target_role, resume_text):
    return f"""You are an expert HR professional and ATS specialist.

Analyse this resume for the role of {target_role}:

{resume_text[:3000]}

Return ONLY valid JSON:
{{
  "overall_score": <0-100>,
  "ats_score": <0-100>,
  "skills_found": ["skill1", "skill2"],
  "missing_skills": ["skill1", "skill2"],
  "strengths": ["strength1", "strength2"],
  "improvements": ["improvement1", "improvement2"],
  "summary": "Brief 2-sentence assessment",
  "formatting_tips": ["tip1", "tip2"],
  "keywords_to_add": ["keyword1", "keyword2"]
}}"""


def company_questions_prompt(num_questions, company_name, role, difficulty):
    return f"""You are an expert who knows interview patterns at top tech companies.

Generate {num_questions} realistic interview questions commonly asked at {company_name}
for a {role} position at {difficulty} difficulty level.

Return ONLY a JSON array:
[
  {{
    "question": "question text",
    "category": "technical|behavioral|system_design|coding",
    "difficulty": "{difficulty}",
    "company_specific": true,
    "tips": "Brief tip for answering"
  }}
]"""


CHAT_SYSTEM_PROMPT = """You are an expert AI career coach and interview preparation assistant.
You help candidates prepare for technical and HR interviews.
Provide interview tips, explain technical concepts, give mock practice, and career guidance.
Be encouraging, professional, and practical. Keep responses concise but helpful."""
