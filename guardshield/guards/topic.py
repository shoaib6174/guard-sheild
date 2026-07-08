import time

from guardshield.guards.base import BaseGuard
from guardshield.models.schemas import GuardInput, GuardResult, GuardStatus, Severity
from guardshield.models.loader import ModelLoader


class TopicGuard(BaseGuard):
    """
    Detects off-topic or blocked content using zero-shot NLI.

    Uses facebook/bart-large-mnli to classify text against a list of
    allowed and blocked topics without any task-specific training.
    """

    def __init__(
        self,
        allowed_topics: list[str] | None = None,
        blocked_topics: list[str] | None = None,
        threshold: float = 0.7,
        model_name: str = "facebook/bart-large-mnli",
    ) -> None:
        super().__init__(fail_closed=False)
        self.allowed_topics = allowed_topics or []
        self.blocked_topics = blocked_topics or []
        self.threshold = threshold
        self.model_name = model_name
        self._loader = ModelLoader()
        self._pipeline = None  # lazy-loaded

    @property
    def name(self) -> str:
        return "topic"

    def _load(self) -> None:
        """Lazy-load the zero-shot classification pipeline."""
        if self._pipeline is None:
            self._pipeline = self._loader.get_pipeline(
                "zero-shot-classification",
                self.model_name,
            )

    def evaluate(self, guard_input: GuardInput) -> GuardResult:
        """
        Run zero-shot topic classification and return a GuardResult.

        Steps:
        1. Lazy-load the pipeline if not already loaded.
        2. Combine allowed_topics + blocked_topics into candidate_labels.
        3. Run inference with multi_label=False.
           Output: {'labels': ['topic1', 'topic2'], 'scores': [0.9, 0.1], ...}
        4. The labels list is sorted by score (highest first).
        5. Check the top label:
           - If it's in blocked_topics and score > threshold -> FAIL
           - If it's in allowed_topics and score > threshold -> PASS
           - If top allowed topic score < threshold -> FAIL (off-topic, low confidence)
        6. Measure latency_ms.
        """
        if self._pipeline is None:
            self._load()

        start_time = time.perf_counter()

        candidate_labels = self.allowed_topics + self.blocked_topics

        result = self._pipeline(
            guard_input.text,
            candidate_labels,
            multi_label=False,
        )

        top_label = result["labels"][0]
        top_score = result["scores"][0]

        if top_label in self.blocked_topics and top_score > self.threshold:
            status = GuardStatus.FAIL
            severity = Severity.HIGH
            confidence = top_score
            message = f"Blocked topic '{top_label}' detected with score {top_score:.3f}"
        elif top_label in self.allowed_topics and top_score > self.threshold:
            status = GuardStatus.PASS
            severity = Severity.LOW
            confidence = top_score
            message = f"Allowed topic '{top_label}' detected with score {top_score:.3f}"
        else:
            status = GuardStatus.FAIL
            severity = Severity.MEDIUM
            confidence = 1.0 - top_score
            message = f"Off-topic or low confidence. Top guess: '{top_label}' score {top_score:.3f}"

        latency_ms = (time.perf_counter() - start_time) * 1000

        return GuardResult(
            guard_name=self.name,
            status=status,
            severity=severity,
            message=message,
            confidence=round(confidence, 3),
            latency_ms=round(latency_ms, 3),
        )
