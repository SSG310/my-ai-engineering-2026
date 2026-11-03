from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import re
from collections import Counter
import httpx

app = FastAPI(title = "Day 3 - AI Workbench API")

@app.get("/health")
def health() -> dict[str,str]:
    return {"status":"ok"}

@app.get("/quote")
def get_quote() -> dict[str, str]:
    try:
        response = httpx.get("https://api.github.com/zen", timeout=5.0)
        response.raise_for_status()
        return {"quote": response.text, "author": "GitHub Zen"}
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail=f"Could not reach quote service: {e}")

STOPWORDS = {
    "the", "and", "is", "in", "to", "of", "a", "that", "it", "on", "for", "with", "as", "this", "by", "an", "be",
    "are", "from", "or", "at", "which", "but", "not", "have", "has", "was", "were", "they", "their", "its", "if",
    "we", "you", "all","been","being","can","do","does","did","will","would","should","could","may","might","must",
    "shall","there","here","when","where","why","how","what","who","whom","whose"
}

class AnalyzeRequest(BaseModel):
    text: str

class AnalyzeResponse(BaseModel):
    word_count: int
    char_count: int
    top_keywords: list[str]


@app.post("/analyze", response_model = AnalyzeResponse)
def analyze(request: AnalyzeRequest)-> AnalyzeResponse:
    text = request.text

    words = re.findall(r"\b[a-zA-Z']+\b", text.lower())
    word_count = len(words)
    char_count = len(text)

    meaningful_words = [w for w in words if w not in STOPWORDS and len(w)>2]
    top_keywords = [word for word, _ in Counter(meaningful_words).most_common(10)]

    return AnalyzeResponse(
        word_count = word_count,
        char_count = char_count,
        top_keywords = top_keywords,
    )