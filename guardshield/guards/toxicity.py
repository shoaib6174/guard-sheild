import time

from guardshield.guards.base import BaseGuard
from guardshield.models.schemas import GuardInput, GuardResult, GuardStatus, Severity
from guardshield.models.loader import ModelLoader


class ToxicityGuard(BaseGuard):
    """
    Detects toxic content using a pre-trained transformer model.

    Uses unitary/toxic-bert to classify text into 6 toxicity categories:
    toxic, severe_toxic, obscene, threat, insult, identity_hate.

    The model is loaded lazily on first use and cached by the ModelLoader singleton
    so multiple guards can share the same pipeline instance.
    """

    def __init__(self, threshold: float = 0.7, model_name: str = "unitary/toxic-bert") -> None:
        super().__init__(fail_closed=True)
        self.threshold = threshold
        self.model_name = model_name
        self._loader = ModelLoader()
        self._pipeline = None  # lazy-loaded on first evaluate() call

    @property
    def name(self) -> str:
        return "toxicity"

    def _load(self) -> None:
        """Lazy-load the toxicity pipeline from the model loader singleton."""
        if self._pipeline is None:
            self._pipeline = self._loader.get_pipeline(
                "text-classification",
                self.model_name,
            )

    def evaluate(self, guard_input: GuardInput) -> GuardResult:
        """
        Run the toxicity model and return a GuardResult.

        Steps:
        1. Lazy-load the pipeline if not already loaded.
        2. Run inference with truncation=True and top_k=None.
           top_k=None returns all 6 label scores as a flat list of dicts.
        3. Check if any label score exceeds the threshold.
        4. If flagged -> status=FAIL, confidence=highest toxic score.
           Severity is CRITICAL for severe_toxic/threat, else HIGH.
        5. If clean -> status=PASS, confidence=1.0 - highest score (certainty it's safe).
        6. Measure latency_ms with time.perf_counter().
        """
        if self._pipeline is None:
            self._load()

        start_time = time.perf_counter()

        # top_k=None returns all label scores. Without it, only the top label is returned.
        results = self._pipeline(
            guard_input.text,
            truncation=True,
            top_k=None,
        )

        # results is a flat list: [{'label': 'toxic', 'score': 0.99}, ...]
        scores = results

        # Find all labels that exceed the configured threshold.
        flagged = [s for s in scores if float(s["score"]) > self.threshold]

        # The highest score among all labels, toxic or not.
        highest = max(float(s["score"]) for s in scores)

        if flagged:
            status = GuardStatus.FAIL
            confidence = highest
            # Elevate severity for the most dangerous categories.
            severity = (
                Severity.CRITICAL
                if any(s["label"] in ("severe_toxic", "threat") for s in flagged)
                else Severity.HIGH
            )
        else:
            status = GuardStatus.PASS
            # Confidence that the text is NOT toxic: inverse of highest toxic score.
            confidence = 1.0 - highest
            severity = Severity.LOW

        latency_ms = (time.perf_counter() - start_time) * 1000

        return GuardResult(
            guard_name=self.name,
            status=status,
            severity=severity,
            message=f"Toxicity highest score: {highest:.3f}",
            confidence=round(confidence, 3),
            latency_ms=round(latency_ms, 3),
        )
