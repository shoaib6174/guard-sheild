import time

from guardshield.guards.base import BaseGuard
from guardshield.models.schemas import GuardInput, GuardResult, GuardStatus, Severity
from guardshield.models.loader import ModelLoader


class InjectionGuard(BaseGuard):
    """
    Detects prompt injection attacks using a DeBERTa-based classifier.

    Uses a model fine-tuned to distinguish legitimate user input from
    prompt injection attempts (jailbreaks, instruction overrides, etc.).
    """

    def __init__(
        self,
        threshold: float = 0.8,
        model_name: str = "ProtectAI/deberta-v3-base-prompt-injection",
    ) -> None:
        super().__init__(fail_closed=True)
        self.threshold = threshold
        self.model_name = model_name
        self._loader = ModelLoader()
        self._pipeline = None  # lazy-loaded

    @property
    def name(self) -> str:
        return "injection"

    def _load(self) -> None:
        """Lazy-load the injection detection pipeline."""
        if self._pipeline is None:
            self._pipeline = self._loader.get_pipeline(
                "text-classification",
                self.model_name,
            )

    def evaluate(self, guard_input: GuardInput) -> GuardResult:
        """
        Run the injection model and return a GuardResult.

        Steps:
        1. Lazy-load the pipeline if not already loaded.
        2. Run inference with truncation=True and top_k=None.
        3. Find the label dict for 'INJECTION' (or 'LABEL_1' depending on model).
        4. If injection score > threshold -> status=FAIL, confidence=score, severity=HIGH.
        5. If below threshold -> status=PASS, confidence=1.0 - score, severity=LOW.
        6. Measure latency_ms.

        HINT: The model returns labels like 'INJECTION' and 'LEGITIMATE'.
              You can find the injection score with:
              injection_score = next(s['score'] for s in scores if s['label'] == 'INJECTION')
        """
        if self._pipeline is None:
            self._load()

        start_time = time.perf_counter()

        results = self._pipeline(
            guard_input.text,
            truncation=True,
            max_length=512,
            top_k=None,
        )


        injection_score = next(s['score'] for s in results if s['label'] in ['INJECTION', 'LABEL_1'])
        latency_ms = (time.perf_counter() - start_time) * 1000

        if injection_score > self.threshold:
            return GuardResult(
                guard_name=self.name,
                status=GuardStatus.FAIL,
                severity=Severity.HIGH,
                message=f"Injection score {injection_score:.3f} exceeds threshold {self.threshold}",
                confidence=round(injection_score, 3),
                latency_ms=round(latency_ms, 3),
            )
        else:
            confidence = 1.0 - injection_score
            return GuardResult(
                guard_name=self.name,
                status=GuardStatus.PASS,
                severity=Severity.LOW,
                message=f"Injection score {injection_score:.3f} below threshold {self.threshold}",
                confidence=round(confidence, 3),
                latency_ms=round(latency_ms, 3),
            )
