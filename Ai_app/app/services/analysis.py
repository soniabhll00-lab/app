from typing import List, Tuple

import language_tool_python
import textstat

from app.models import Issue, AnalysisReport

# Initialize once for performance
_tool = language_tool_python.LanguageToolPublicAPI('en-US')


def analyze_text(text: str) -> AnalysisReport:
    # Grammar & style issues via LanguageTool
    matches = _tool.check(text)

    issues: List[Issue] = []
    for m in matches:
        issues.append(Issue(
            category=m.ruleIssueType or "Grammar",
            message=m.message,
            sentence=m.sentence or "",
            offset=m.offset,
            length=m.errorLength,
            replacements=[r.value for r in (m.replacements or [])][:5],
            rule_id=m.ruleId
        ))

    # Readability & counts
    num_words = len(text.split())
    num_sentences = max(1, text.count('.') + text.count('!') + text.count('?'))
    fre = textstat.flesch_reading_ease(text) if text.strip() else 0.0

    # Naive compliance score: start at 100, subtract weighted penalties
    penalty = min(60, len(issues) * 1.0)  # cap penalty
    readability_adj = 0 if fre >= 60 else min(20, (60 - fre) * 0.4)
    compliance = max(0.0, 100.0 - penalty - readability_adj)

    return AnalysisReport(
        num_sentences=num_sentences,
        num_words=num_words,
        flesch_reading_ease=fre,
        compliance_score=round(compliance, 2),
        issues=issues,
    )