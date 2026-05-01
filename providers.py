"""
Free AI Provider — Uses g4f with PollinationsAI (fast, free, no auth).
NO API keys, NO sign-in, NO setup. Just works.
"""

from g4f.client import Client
import g4f

MODELS = {
    "gpt": {"id": "openai", "name": "GPT-4o Mini"},
}


class FreeAIProvider:
    """Zero-setup AI provider. Uses PollinationsAI via g4f — fast and free."""

    def __init__(self):
        self.client = Client(provider=g4f.Provider.PollinationsAI)

    def _call(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model="openai",
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.choices[0].message.content or ""
        # Strip ad/promo lines g4f sometimes appends
        lines = text.strip().split("\n")
        clean = [
            l for l in lines
            if "op.wtf" not in l.lower()
            and not (l.strip().startswith("http") and len(l.strip()) < 60 and "proxy" in l.lower())
        ]
        return "\n".join(clean).strip()

    def generate_study_path(self, topic: str) -> list:
        prompt = f"""You are an expert curriculum designer. Create a comprehensive day-wise study path for: **{topic}**.

RULES:
1. Break the topic into a logical day-wise learning path (15-30 days).
2. Each day has a clear title and 3-5 specific sub-topics.
3. Order from foundational to advanced.
4. Each day = roughly 3-5 hours of study.
5. Every day teaches NEW material. No review days.

FORMAT (follow EXACTLY):
## Day 1: [Title]
- Sub-topic 1
- Sub-topic 2
- Sub-topic 3

## Day 2: [Title]
- Sub-topic 1
- Sub-topic 2

...continue for all days.

Generate now for: {topic}"""
        result = self._call(prompt)
        return [("GPT-4o Mini", result)] if result and len(result) > 50 else []

    def generate_day_resource(self, topic: str, day_number: int, day_title: str, subtopics: str) -> list:
        is_coding = any(kw in topic.lower() for kw in [
            'python', 'java', 'coding', 'programming', 'javascript',
            'c++', 'c#', 'web', 'sql', 'html', 'css', 'react', 'node',
            'rust', 'go', 'kotlin', 'swift', 'ruby', 'php', 'typescript',
        ])

        code_inst = (
            "Provide 2-3 COMPLETE, runnable code examples per concept with LINE-BY-LINE explanations."
            if is_coding else
            "Explain underlying processes, mechanisms, and scientific details step by step."
        )
        practice_inst = (
            "Provide 8-10 coding problems (Easy to Hard) with complete solutions."
            if is_coding else
            "Provide 8-10 practice questions (Easy to Hard) with detailed solutions."
        )

        prompt = f"""You are a world-class professor writing a detailed textbook chapter.

TOPIC: {topic}
CHAPTER: Day {day_number} - {day_title}
CONCEPTS: {subtopics}

Write a COMPLETE, DETAILED chapter. For EACH concept:
1. Full explanation (4-5 paragraphs minimum) - explain from scratch
2. Real-world analogies
3. {code_inst}
4. Common mistakes and misconceptions
5. Key takeaways in > blockquotes after each section

Then add a practice section:
## Practice Exercises
{practice_inst}
For each: problem statement, hints, complete detailed solution.

## Self-Assessment Checklist
10 items: "After studying this, I should be able to..."

CRITICAL: This is NOT a summary. Write FULL detailed study material (2000+ words).

BEGIN:"""

        result = self._call(prompt)
        return [("GPT-4o Mini", result)] if result and len(result) > 100 else []
