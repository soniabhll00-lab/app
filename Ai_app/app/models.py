from pydantic import BaseModel, Field
from typing import List, Optional

class Issue(BaseModel):
    category: str
    message: str
    sentence: str
    offset: int
    length: int
    replacements: List[str] = Field(default_factory=list)
    rule_id: Optional[str] = None

class AnalysisReport(BaseModel):
    num_sentences: int
    num_words: int
    flesch_reading_ease: float
    compliance_score: float
    issues: List[Issue]

class AnalyzeResponse(BaseModel):
    filename: str
    report: AnalysisReport

class ModifyRequest(BaseModel):
    strategy: str = Field(description="auto|conservative|aggressive", default="auto")

class ModifyResponse(BaseModel):
    filename: str
    download_path: str
    changed_sentences: int