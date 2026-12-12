
import joblib
import pandas as pd

from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


# --------------------------------------------------
# LOAD MODELS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
FRONTEND_DIR = BASE_DIR / "frontend"

mental_model = joblib.load(
    MODELS_DIR / "mental_health_models.pkl"
)

emotion_data = joblib.load(
    MODELS_DIR / "emotion_model.pkl"
)

emotion_model = emotion_data["model"]
tfidf_vect = emotion_data["tfidf"]
emotion_numbers = emotion_data["emotion_numbers"]

# Convert numeric emotion labels back to original labels
emotion_labels = {
    int(value): str(label)
    for label, value in emotion_numbers.items()
}

EMOTION_VALENCE = {
    "sadness": -1.0,
    "fear": -1.0,
    "anger": -0.5,
    "surprise": 0.0,
    "love": 1.0,
    "joy": 1.0,
}
MAX_EMOTION_PENALTY = 2.0


# --------------------------------------------------
# APP
# --------------------------------------------------

app = FastAPI(
    title="Student Wellness Analytics API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


top_countries = [
    "Other",
    "India",
    "USA",
    "Canada",
    "Australia",
    "UK",
    "Germany",
    "Mexico",
    "Turkey",
    "France"
]


# --------------------------------------------------
# RANDOM FOREST INPUT
# --------------------------------------------------

class StudentData(BaseModel):

    age: int = Field(..., ge=10, le=100)

    gender: Literal["Male", "Female"]

    country: str

    academic_level: Literal[
        "Undergraduate",
        "Graduate",
        "High School"
    ]

    most_used_platform: Literal[
        "Facebook",
        "LinkedIn",
        "Instagram",
        "Snapchat",
        "Twitter",
        "YouTube",
        "TikTok",
        "LINE",
        "KakaoTalk",
        "VKontakte",
        "WhatsApp",
        "WeChat"
    ]

    purpose_of_use: Literal[
        "Networking",
        "Education",
        "Entertainment",
        "News"
    ]

    avg_daily_usage_hours: float = Field(..., ge=0, le=24)

    daily_unlocks: int = Field(..., ge=0)

    study_hours: float = Field(..., ge=0, le=24)

    physical_activity_hours: float = Field(..., ge=0, le=24)

    sleep_hours_per_night: float = Field(..., ge=0, le=24)

    stress_level: Literal[
        "Medium",
        "Low",
        "Very High",
        "High"
    ]


class PredictionResponse(BaseModel):
    predicted_mental_health_score: float


# --------------------------------------------------
# NLP INPUT
# --------------------------------------------------

class EmotionInput(BaseModel):

    text: str = Field(
        ...,
        min_length=1,
        max_length=2000
    )


class EmotionBatchInput(BaseModel):

    answers: list[str] = Field(
        ...,
        min_length=5,
        max_length=5
    )


class WellnessReportInput(BaseModel):

    initial_lifestyle_score: float = Field(
        ...,
        ge=0,
        le=10
    )

    answers: list[str] = Field(
        ...,
        min_length=5,
        max_length=5
    )


class EmotionResult(BaseModel):
    question_number: int
    answer: str
    emotion: str
    confidence: Optional[float]


class WellnessReportResponse(BaseModel):
    initial_lifestyle_score: float
    final_wellness_score: float
    emotional_valence: float
    emotional_penalty: float
    emotional_pattern: str
    emotion_counts: dict[str, int]
    results: list[EmotionResult]


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.get("/")
def greet():

    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/health")
def health_check():

    return {
        "message": "Student Wellness Analytics API is running"
    }


# --------------------------------------------------
# RANDOM FOREST PREDICTION
# --------------------------------------------------

@app.post(
    "/predict",
    response_model=PredictionResponse
)
def predict(data: StudentData):

    country_group = (
        data.country
        if data.country in top_countries
        else "Other"
    )

    input_row = pd.DataFrame([{

        "Age": data.age,
        "Gender": data.gender,
        "Country": data.country,
        "Academic_Level": data.academic_level,
        "Most_Used_Platform": data.most_used_platform,
        "Purpose_Of_Use": data.purpose_of_use,
        "Avg_Daily_Usage_Hours": data.avg_daily_usage_hours,
        "Daily_Unlocks": data.daily_unlocks,
        "Study_Hours": data.study_hours,
        "Physical_Activity_Hours": data.physical_activity_hours,
        "Sleep_Hours_Per_Night": data.sleep_hours_per_night,
        "Stress_Level": data.stress_level,
        "group_country": country_group

    }])

    prediction = mental_model.predict(input_row)[0]

    return PredictionResponse(
        predicted_mental_health_score=round(
            float(prediction), 2
        )
    )


# --------------------------------------------------
# NLP ANSWER VALIDATION
# --------------------------------------------------

def validate_answer(answer: str, question_number: int) -> Optional[str]:

    words = answer.strip().split()
    word_count = len(words)

    normalized = answer.strip().lower().strip(" .,!?" )

    if not normalized:
        return "Please enter an answer."

    if len(answer) > 2000:
        return "Each answer must be 2000 characters or fewer."

    # Question 1:
    # Short meaningful answers such as "good" are allowed.
    if question_number == 1:

        if len(normalized) < 2:
            return "Please provide a meaningful answer."

    # Question 2:
    # Require a brief explanation.
    elif question_number == 2:

        if word_count < 3:
            return (
                "Please elaborate a little more "
                "on your answer."
            )

    # Questions 3, 4 and 5:
    # Reject yes/no and very short answers.
    else:

        if normalized in [
            "yes",
            "no",
            "yeah",
            "yep",
            "nope"
        ]:
            return "Please explain your answer."

        if word_count < 3:
            return "Please provide a little more detail."

    return None


# --------------------------------------------------
# NLP EMOTION PREDICTION
# --------------------------------------------------

def predict_emotion(text: str):

    cleaned_text = text.strip().lower()

    if not cleaned_text:

        raise HTTPException(
            status_code=400,
            detail="Please enter an answer."
        )

    # Transform text using the saved TF-IDF vectorizer
    vector = tfidf_vect.transform([cleaned_text])

    # Predict numeric emotion
    prediction = int(
        emotion_model.predict(vector)[0]
    )

    # Convert numeric label into original emotion
    emotion = emotion_labels.get(
        prediction,
        "Unknown"
    )

    confidence = None

    # Get classifier confidence if supported
    if hasattr(emotion_model, "predict_proba"):

        probabilities = emotion_model.predict_proba(vector)[0]

        confidence = round(
            float(max(probabilities)) * 100,
            2
        )

    return {
        "emotion": emotion,
        "confidence": confidence
    }


def predict_answers(answers: list[str]) -> list[dict]:

    results = []

    for index, answer in enumerate(answers, start=1):

        error = validate_answer(answer, index)

        if error:

            raise HTTPException(
                status_code=400,
                detail=f"Question {index}: {error}"
            )

        result = predict_emotion(answer)

        results.append({
            "question_number": index,
            "answer": answer,
            **result
        })

    return results


def build_wellness_report(
    initial_lifestyle_score: float,
    results: list[dict]
) -> dict:

    emotion_counts = {}
    valences = []

    for result in results:

        emotion = result["emotion"].strip().lower()

        if emotion not in EMOTION_VALENCE:
            raise HTTPException(
                status_code=500,
                detail=f"Unsupported emotion label: {result['emotion']}"
            )

        emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        valences.append(EMOTION_VALENCE[emotion])

    mean_valence = sum(valences) / len(valences)
    penalty = MAX_EMOTION_PENALTY * max(0.0, -mean_valence)
    final_score = max(
        0.0,
        min(10.0, initial_lifestyle_score - penalty)
    )

    if mean_valence < -0.2:
        pattern = "Predictions leaned toward negative-valence labels."
    elif mean_valence > 0.2:
        pattern = "Predictions leaned toward positive-valence labels."
    else:
        pattern = "Predictions were mixed or broadly neutral."

    return {
        "initial_lifestyle_score": round(initial_lifestyle_score, 2),
        "final_wellness_score": round(final_score, 2),
        "emotional_valence": round(mean_valence, 2),
        "emotional_penalty": round(penalty, 2),
        "emotional_pattern": pattern,
        "emotion_counts": emotion_counts,
        "results": results
    }


# --------------------------------------------------
# SINGLE EMOTION PREDICTION
# --------------------------------------------------

@app.post("/emotion/predict")
def emotion_predict(data: EmotionInput):

    return predict_emotion(data.text)


# --------------------------------------------------
# BATCH EMOTION PREDICTION
# --------------------------------------------------

@app.post("/emotion/predict-batch")
def emotion_predict_batch(data: EmotionBatchInput):

    results = predict_answers(data.answers)

    return {
        "results": results
    }


@app.post(
    "/wellness/report",
    response_model=WellnessReportResponse
)
def wellness_report(data: WellnessReportInput):

    results = predict_answers(data.answers)

    return build_wellness_report(
        data.initial_lifestyle_score,
        results
    )


app.mount(
    "/",
    StaticFiles(directory=FRONTEND_DIR),
    name="frontend"
)
