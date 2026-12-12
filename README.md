# 🧠 Student Wellness Analytics – Mental Health Signal

A machine learning-based web application that analyzes students' lifestyle habits and emotional responses to generate an informational wellness score using lifestyle prediction and emotion classification models.

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-green?logo=fastapi)
![ML](https://img.shields.io/badge/Domain-Machine_Learning-orange)
![JavaScript](https://img.shields.io/badge/Frontend-JavaScript-yellow?logo=javascript)
![GitHub](https://img.shields.io/badge/Status-Completed-success)

## Features
- Student lifestyle score prediction using Random Forest.
- Five-question emotional check-in.
- Emotion detection from text responses.
- Supports Sadness, Fear, Anger, Surprise, Love, and Joy.
- Combined wellness score using lifestyle and emotional analysis.
- Interactive questionnaire with Previous/Next navigation.
- Individual emotion predictions in the final report.
- Input validation using FastAPI.

## Tech Stack
Python | Pandas | NumPy | Scikit-learn | FastAPI | Joblib | HTML | CSS | JavaScript

## Workflow
```text
Lifestyle Questionnaire → Lifestyle Data Processing
→ Random Forest Model → Initial Lifestyle Score

Emotional Check-in → Text Preprocessing
→ Emotion Classification → Emotion Predictions
→ Average Emotional Valence

Initial Lifestyle Score + Emotional Valence
→ Combined Wellness Score → Final Report
```

## Wellness Score Calculation

```python
final_score = clamp(
    lifestyle_score - 2 * max(0, -mean_valence),
    0,
    10
)
```

- Negative emotional patterns can reduce the lifestyle score by up to 2 points.
- Neutral and positive emotional patterns do not reduce the score.
- Final score is restricted to the range of 0–10.

## Run Locally

```bash
git clone https://github.com/Shravanshetty456/Student-Wellness-Analytics.git

cd Student-Wellness-Analytics

pip install -r requirements.txt

uvicorn main:app --reload
```

Open in your browser:

```text
http://127.0.0.1:8000
```

## Future Scope
- Improve emotion classification performance.
- Experiment with additional ML algorithms.
- Add interactive wellness data visualizations.
- Enhance the questionnaire with additional lifestyle factors.
- Improve the wellness scoring methodology.

## Author
**Shravan Shetty**

[GitHub](https://github.com/Shravanshetty456)

## Disclaimer
This project is for educational and informational purposes only. It does not provide clinical assessments or medical diagnoses and is not a substitute for professional mental health support. Emotion predictions may not accurately represent an individual's actual emotional state.
