"""
Prompt templates for the Deep Study Path Generator.
These prompts are designed to elicit extremely detailed, comprehensive content
with NO summaries — only full learning material.
"""


def get_study_path_prompt(topic: str) -> str:
    """Generate the prompt for creating a day-wise study path."""
    return f"""You are an expert curriculum designer. Create a comprehensive, day-wise study path for the topic: **{topic}**.

RULES:
1. Break the entire topic into a logical day-wise learning path (typically 15-30 days depending on topic depth).
2. Each day must have a clear title and a list of specific sub-topics to cover that day.
3. Order the days from foundational concepts to advanced topics.
4. Each day should represent roughly 3-5 hours of focused study.
5. DO NOT include any summaries, reviews, or recap days — every day must teach NEW material.

OUTPUT FORMAT (follow this EXACTLY):
## Day 1: [Title]
- Sub-topic 1
- Sub-topic 2
- Sub-topic 3

## Day 2: [Title]
- Sub-topic 1
- Sub-topic 2
- Sub-topic 3

... and so on.

Generate the complete study path now for: {topic}"""


def get_day_sheet_prompt(topic: str, day_number: int, day_title: str, day_subtopics: str) -> str:
    """Generate the prompt for creating a detailed day sheet."""
    return f"""You are a world-class teacher and textbook author. Write an EXTREMELY DETAILED, COMPREHENSIVE learning sheet for the following study day.

TOPIC: {topic}
DAY {day_number}: {day_title}
SUB-TOPICS TO COVER: {day_subtopics}

CRITICAL RULES — READ CAREFULLY:
1. DO NOT SUMMARIZE. I repeat: DO NOT WRITE SUMMARIES. Write FULL, DETAILED explanations as if you are writing a textbook chapter.
2. For EVERY concept, provide:
   - A complete, thorough explanation (minimum 3-5 paragraphs per concept)
   - Real-world analogies and examples
   - If it's a coding topic: provide MULTIPLE complete code examples with line-by-line explanations
   - If it's a science topic: provide detailed mechanisms, diagrams descriptions, and real-world applications
   - Common mistakes and misconceptions
   - Practice problems or exercises with solutions
3. Use clear headings and sub-headings (## and ###) to organize the content.
4. Include tables, comparisons, and structured data where relevant.
5. The output should be LONG — at minimum 2000-3000 words. This is a FULL learning resource, not a summary.
6. Write as if the reader has NO prior knowledge of this specific sub-topic.
7. Include "Key Points to Remember" boxes (use > blockquotes) after each major section.
8. End with 5-10 practice problems/exercises with detailed solutions.

BEGIN THE DETAILED LEARNING SHEET NOW:"""
