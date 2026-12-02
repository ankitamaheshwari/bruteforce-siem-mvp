import json
from functools import lru_cache
from app.config import settings

@lru_cache(maxsize=1)
def _pipeline():
    from transformers import pipeline
    return pipeline("text-classification", model=settings.classifier_model_path,
                    tokenizer=settings.classifier_model_path, top_k=1)

def classify(event):
    if settings.classifier_mode == "transformers":
        output = _pipeline()(json.dumps(event, ensure_ascii=False))[0]
        label, score = str(output["label"]).lower(), float(output["score"])
    else:
        # Development-only heuristic, not a trained DeBERTa detector.
        p = event.get("payload") or event
        failed = int(p.get("failed_attempts", p.get("failure_count", 0)) or 0)
        alert = str(p.get("alert_name", event.get("event_type", ""))).lower()
        terms = ("brute", "password spray", "failed sign-in", "authentication failure")
        if failed >= 10 or any(t in alert for t in terms):
            label, score = "brute_force", min(0.99, 0.72 + min(failed, 100) / 400)
        else:
            label, score = "unknown", 0.50
    return {"label": label, "confidence": score,
            "accepted": label == "brute_force" and score >= settings.classifier_threshold,
            "classifier_mode": settings.classifier_mode}
