from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
import anthropic
import sqlite3


load_dotenv(".env")
client= anthropic.Anthropic()
app= FastAPI()

DB= "reviews.db"

with sqlite3.connect(DB) as conn:
    conn.execute("""CREATE TABLE IF NOT EXISTS reviews(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT,
    sentiment TEXT,
    confidence INTEGER,
    reason TEXT)
""" )

class ReviewIn(BaseModel):
    text: str

class Review(BaseModel):
    sentiment: str
    confidence: int
    reason: str

@app.get("/")
def home():
    return {"message": "Hello! The review API is running."}

@app.post("/analyze")
def analyze(review: ReviewIn):
    response= client.messages.parse(
        model= "claude-haiku-5-5",
        max_tokens= 1000,
        system= "Classify the movie review. sentiment must be 'positive' or 'negative'. confidence is 0-100",

        messages=[
            {"role": "user", "content": review.text}
        ],
        output_format= Review
    )

    result = response.parsed_output

    with sqlite3.connect(DB) as conn:
        conn.execute(
            "INSERT INTO reviews (text, sentiment, confidence, reason) VALUES (?, ?, ?, ?)",
            (review.text, result.sentiment, result.confidence, result.reason)
        )

    return result

@app.get("/history")
def history():
    with sqlite3.connect(DB) as conn:
        rows = conn.execute(
            "SELECT id, text, sentiment, confidence FROM reviews ORDER BY id DESC"   
        ).fetchall()
    return [{"id": r[0], "text": r[1], "sentiment": r[2], "confidence": r[3]} for r in rows]