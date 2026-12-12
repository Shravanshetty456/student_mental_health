// ================================================
// STUDENT WELLNESS ANALYTICS
// ================================================

const API_BASE = window.location.origin;

const predictForm = document.getElementById("predict-form");
const stateIdle = document.getElementById("state-idle");
const stateLoading = document.getElementById("state-loading");
const stateError = document.getElementById("state-error");
const stateResult = document.getElementById("state-result");
const errorMessage = document.getElementById("error-message");
const retryButton = document.getElementById("error-retry-btn");

const checkinPanel = document.getElementById("checkin-panel");
const emotionLoading = document.getElementById("emotion-loading");
const emotionResultPanel = document.getElementById("emotion-result-panel");
const answerField = document.getElementById("emotion-answer");
const answerError = document.getElementById("answer-error");
const characterCount = document.getElementById("character-count");
const questionNumber = document.getElementById("question-number");
const questionText = document.getElementById("question-text");
const questionCounter = document.getElementById("question-counter");
const progressPercentage = document.getElementById("progress-percentage");
const progressFill = document.getElementById("checkin-progress-fill");
const nextQuestionButton = document.getElementById("next-question-btn");
const previousQuestionButton = document.getElementById("previous-question-btn");

const reportScore = document.getElementById("report-score-number");
const emotionDetails = document.getElementById("emotion-details");
const restartButton = document.getElementById("restart-report-btn");
const stressLevelInput = document.getElementById("stress_level");
const stressLevelButtons = document.querySelectorAll("#stress_level_group .segment");

const questions = [
    "How have you been feeling emotionally over the past few days?",
    "What do you usually do when you feel stressed or overwhelmed?",
    "How motivated do you feel to attend classes and complete your academic work?",
    "Have you been feeling lonely, disconnected, or supported by people around you?",
    "What is one thing that has been bothering you recently?"
];

const answers = ["", "", "", "", ""];
const emotionMeanings = {
    sadness: "The text classifier associates this label with words about feeling low or disappointed.",
    anger: "The text classifier associates this label with frustration or irritation.",
    love: "The text classifier associates this label with affection, warmth, or care.",
    surprise: "The text classifier associates this label with unexpected or startling experiences.",
    fear: "The text classifier associates this label with worry or uncertainty.",
    joy: "The text classifier associates this label with happiness or positive experiences."
};
let currentQuestion = 0;
let lifestyleScore = null;

stressLevelButtons.forEach((button) => {
    button.setAttribute("aria-pressed", "false");
    button.addEventListener("click", () => {
        stressLevelInput.value = button.dataset.value;

        stressLevelButtons.forEach((option) => {
            const selected = option === button;
            option.classList.toggle("active", selected);
            option.setAttribute("aria-pressed", String(selected));
        });
    });
});


function showResultState(state) {
    stateIdle.hidden = state !== stateIdle;
    stateLoading.hidden = state !== stateLoading;
    stateError.hidden = state !== stateError;
    stateResult.hidden = state !== stateResult;
}


function getErrorMessage(data, fallback) {
    if (typeof data.detail === "string") {
        return data.detail;
    }

    if (Array.isArray(data.detail)) {
        return data.detail.map((item) => item.msg).join(" ");
    }

    return fallback;
}


function collectLifestyleData() {
    const formData = new FormData(predictForm);

    return {
        age: Number(formData.get("age")),
        gender: formData.get("gender"),
        country: formData.get("country"),
        academic_level: formData.get("academic_level"),
        most_used_platform: formData.get("most_used_platform"),
        purpose_of_use: formData.get("purpose_of_use"),
        avg_daily_usage_hours: Number(formData.get("avg_daily_usage_hours")),
        daily_unlocks: Number(formData.get("daily_unlocks")),
        study_hours: Number(formData.get("study_hours")),
        physical_activity_hours: Number(formData.get("physical_activity_hours")),
        sleep_hours_per_night: Number(formData.get("sleep_hours_per_night")),
        stress_level: formData.get("stress_level")
    };
}


predictForm.addEventListener("submit", (event) => {
    event.preventDefault();
});


function validateAnswer(answer, index) {
    const cleaned = answer.trim();
    const normalized = cleaned.toLowerCase().replace(/^[ .,!?]+|[ .,!?]+$/g, "");

    if (!normalized) {
        return "Please enter an answer before continuing.";
    }

    if (cleaned.length > 2000) {
        return "Each answer must be 2000 characters or fewer.";
    }

    if (index === 0) {
        return normalized.length < 2
            ? "Please describe how you have been feeling."
            : null;
    }

    if (cleaned.split(/\s+/).length < 3) {
        return index === 1
            ? "Please elaborate a little more on your answer."
            : "Please provide a little more detail.";
    }

    return null;
}


function updateCharacterCount() {
    characterCount.textContent = `${answerField.value.length} / 2000`;
}


function renderQuestion() {
    const visibleQuestion = currentQuestion + 1;
    const percent = visibleQuestion * 20;

    questionNumber.textContent =
        `QUESTION ${String(visibleQuestion).padStart(2, "0")}`;
    questionCounter.textContent = `QUESTION ${visibleQuestion} OF 5`;
    questionText.textContent = questions[currentQuestion];
    answerField.value = answers[currentQuestion];
    progressPercentage.textContent = `${percent}%`;
    progressFill.style.width = `${percent}%`;
    answerError.textContent = "";
    updateCharacterCount();

    previousQuestionButton.hidden = currentQuestion === 0;
    nextQuestionButton.querySelector("span").textContent =
        currentQuestion === questions.length - 1
            ? "Submit wellness assessment"
            : "Next question";
}


answerField.addEventListener("input", updateCharacterCount);


previousQuestionButton.addEventListener("click", () => {
    answers[currentQuestion] = answerField.value;

    if (currentQuestion > 0) {
        currentQuestion -= 1;
        renderQuestion();
    }
});


nextQuestionButton.addEventListener("click", async () => {
    const answer = answerField.value.trim();
    const validationError = validateAnswer(answer, currentQuestion);

    if (validationError) {
        answerError.textContent = validationError;
        return;
    }

    answers[currentQuestion] = answer;

    if (currentQuestion < questions.length - 1) {
        currentQuestion += 1;
        renderQuestion();
        return;
    }

    await submitEmotionAnswers();
});


async function submitEmotionAnswers() {
    if (!predictForm.reportValidity()) {
        answerError.textContent = "Complete the lifestyle form above before submitting.";
        return;
    }

    const data = collectLifestyleData();

    if (!data.stress_level) {
        answerError.textContent = "Choose a stress level in the lifestyle form before submitting.";
        return;
    }

    nextQuestionButton.disabled = true;
    previousQuestionButton.disabled = true;
    emotionLoading.hidden = false;
    answerError.textContent = "";

    try {
        const lifestyleResponse = await fetch(`${API_BASE}/predict`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data)
        });
        const lifestyleResult = await lifestyleResponse.json();

        if (!lifestyleResponse.ok) {
            throw new Error(
                getErrorMessage(lifestyleResult, "Lifestyle prediction failed.")
            );
        }

        if (!Number.isFinite(lifestyleResult.predicted_mental_health_score)) {
            throw new Error("The lifestyle model returned an invalid score.");
        }

        lifestyleScore = lifestyleResult.predicted_mental_health_score;

        const response = await fetch(`${API_BASE}/wellness/report`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                initial_lifestyle_score: lifestyleScore,
                answers
            })
        });
        const report = await response.json();

        if (!response.ok) {
            throw new Error(getErrorMessage(report, "Wellness report generation failed."));
        }

        if (!Array.isArray(report.results) || report.results.length !== 5) {
            throw new Error("The server returned an incomplete emotion report.");
        }

        renderWellnessReport(report);
        checkinPanel.hidden = true;
        emotionResultPanel.hidden = false;
    } catch (error) {
        answerError.textContent =
            error.message || "Unable to connect to the emotion analysis server.";
    } finally {
        emotionLoading.hidden = true;
        nextQuestionButton.disabled = false;
        previousQuestionButton.disabled = currentQuestion === 0;
    }
}


function renderWellnessReport(report) {
    reportScore.textContent = Number(report.final_wellness_score).toFixed(2);

    emotionDetails.replaceChildren();
    report.results.forEach((result) => {
        const meaning = emotionMeanings[result.emotion.toLowerCase()];

        if (!meaning) {
            throw new Error(`No mood explanation is available for "${result.emotion}".`);
        }

        const item = document.createElement("div");
        item.className = "emotion-detail-item";

        const label = document.createElement("strong");
        label.textContent = `Question ${result.question_number}: ${result.emotion}`;

        const explanation = document.createElement("p");
        explanation.textContent = meaning;

        item.append(label, explanation);
        emotionDetails.appendChild(item);
    });

}


retryButton.addEventListener("click", () => {
    showResultState(stateIdle);
});


restartButton.addEventListener("click", () => {
    window.location.reload();
});
