# Student Wellness Analytics – Mental Health Signal

## Run locally

Install the dependencies and start the FastAPI application from this directory:

```powershell
python -m pip install -r requirements.txt
python -m uvicorn main:app --reloadV
```

Open `http://127.0.0.1:8000/` to use the application. The API documentation is
available at `http://127.0.0.1:8000/docs`.

## Wellness score

The Random Forest output is kept as a starting lifestyle score and is not shown
as the final result before the five-question emotional check-in. The existing
emotion classifier labels map to these valences: sadness/fear = -1, anger =
-0.5, surprise = 0, and love/joy = +1.

The final score is:

```text
final = clamp(lifestyle score - 2 × max(0, -mean emotion valence), 0, 10)
```

This allows negative-valence patterns to reduce the score by at most 2 points.
Positive or neutral patterns do not reduce it or raise it above the lifestyle
starting score. This is a transparent, non-clinical scoring rule, not a medical
assessment or diagnosis.