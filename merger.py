"""
Content Merger Module.
Takes outputs from multiple AI providers, cross-references them,
and produces a single enriched result by keeping the most detailed
version of each section and adding unique insights from all sources.
"""

import re


def _extract_sections(content: str) -> dict:
    """Split markdown content into sections keyed by header text."""
    sections = {}
    current_header = "__intro__"
    current_lines = []

    for line in content.split("\n"):
        if re.match(r"^#{1,3}\s", line):
            if current_lines:
                sections[current_header] = "\n".join(current_lines)
            current_header = re.sub(r"^#+\s*", "", line).strip().lower()
            current_lines = [line]
        else:
            current_lines.append(line)

    if current_lines:
        sections[current_header] = "\n".join(current_lines)

    return sections


def _header_similarity(h1: str, h2: str) -> float:
    """Calculate word-overlap similarity between two header strings."""
    words1 = set(h1.lower().split())
    words2 = set(h2.lower().split())
    union = words1 | words2
    if not union:
        return 0.0
    return len(words1 & words2) / len(union)


def merge_contents(results: list) -> str:
    """
    Merge outputs from multiple providers into a single enriched document.

    Args:
        results: List of (provider_name, content_string) tuples.

    Returns:
        Merged markdown string with the most detailed content from all sources.
    """
    if not results:
        return "No content was generated. Please check your API keys."

    if len(results) == 1:
        return results[0][1]

    # Sort by content length — longest (most detailed) first
    results_sorted = sorted(results, key=lambda x: len(x[1]), reverse=True)
    base_name, base_content = results_sorted[0]
    base_sections = _extract_sections(base_content)

    # Track which headers from other providers have been matched
    matched_other_headers = set()

    # For each base section, check if any other provider has a longer version
    merged_sections = {}
    for header, content in base_sections.items():
        best_content = content
        best_source = base_name

        for other_name, other_content in results_sorted[1:]:
            other_sections = _extract_sections(other_content)
            for other_header, other_section_content in other_sections.items():
                sim = _header_similarity(header, other_header)
                if sim >= 0.5 and len(other_section_content) > len(best_content):
                    best_content = other_section_content
                    best_source = other_name
                    matched_other_headers.add(other_header)

        merged_sections[header] = best_content

    # Add unique sections from other providers that weren't matched
    for other_name, other_content in results_sorted[1:]:
        other_sections = _extract_sections(other_content)
        for header, content in other_sections.items():
            if header in matched_other_headers or header == "__intro__":
                continue
            # Check if this header is similar to any existing merged header
            is_duplicate = False
            for merged_header in merged_sections:
                if _header_similarity(header, merged_header) >= 0.4:
                    is_duplicate = True
                    break
            if not is_duplicate and len(content.strip()) > 50:
                merged_sections[header] = (
                    content + f"\n\n> 📌 *Additional insight contributed by {other_name}*"
                )

    # Reconstruct the document preserving order
    output_parts = []
    for header, content in merged_sections.items():
        output_parts.append(content)

    return "\n\n".join(output_parts)
