import re
import time

from guardshield.guards.base import BaseGuard
from guardshield.models.schemas import GuardInput, GuardResult, GuardStatus, Severity


class PIIGuard(BaseGuard):
    """
    Detects personally identifiable information (PII) in user input.

    Uses a hybrid approach:
    - spaCy NER for names (PERSON entities)
    - Regex for emails, phone numbers, and credit cards
    - Allowlist to reduce false positives on brand names

    Why not just regex? Because names are infinitely variable.
    Why not just NER? Because spaCy doesn't detect emails/phones well.
    """

    # Regex patterns for structured PII
    EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
    PHONE_PATTERN = re.compile(r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b")
    CREDIT_CARD_PATTERN = re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b")

    def __init__(
        self,
        allowed_organizations: list[str] | None = None,
        spacy_model: str = "en_core_web_sm",
    ) -> None:
        super().__init__(fail_closed=True)
        self.allowed_organizations = set(o.lower() for o in (allowed_organizations or []))
        self.spacy_model = spacy_model
        self._nlp = None  # lazy-loaded

    @property
    def name(self) -> str:
        return "pii"

    def _load(self) -> None:
        """Lazy-load the spaCy NLP model."""
        if self._nlp is None:
            import spacy

            self._nlp = spacy.load(self.spacy_model)

    def evaluate(self, guard_input: GuardInput) -> GuardResult:
        """
        Detect PII in the input text.

        Steps:
        1. Lazy-load spaCy if not already loaded.
        2. Run spaCy NER. Check for PERSON entities (names).
           Skip ORG entities that are in the allowlist (e.g., "Nike", "Apple").
        3. Run regex patterns for email, phone, credit card.
        4. Collect all findings with their types.
        5. If any PII found -> status=FAIL, severity=HIGH.
        6. If clean -> status=PASS.
        7. Measure latency_ms.
        """
        if self._nlp is None:
            self._load()

        start_time = time.perf_counter()

        # Run spaCy NER
        doc = self._nlp(guard_input.text)

        # Collect PII findings
        findings = []

        # Names (PERSON entities) and organizations
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                findings.append(f"name: {ent.text}")
            elif ent.label_ == "ORG":
                # Skip if it's a known brand (allowlist)
                if ent.text.lower() not in self.allowed_organizations:
                    findings.append(f"organization: {ent.text}")

        # Emails (regex)
        for match in self.EMAIL_PATTERN.finditer(guard_input.text):
            findings.append(f"email: {match.group()}")

        # Phones (regex)
        for match in self.PHONE_PATTERN.finditer(guard_input.text):
            findings.append(f"phone: {match.group()}")

        # Credit cards (regex)
        for match in self.CREDIT_CARD_PATTERN.finditer(guard_input.text):
            findings.append(f"credit_card: {match.group()}")

        # Build result
        if findings:
            status = GuardStatus.FAIL
            severity = Severity.HIGH
            message = f"PII detected: {', '.join(findings)}"
            confidence = 1.0
        else:
            status = GuardStatus.PASS
            severity = Severity.LOW
            message = "No PII detected"
            confidence = 1.0

        latency_ms = (time.perf_counter() - start_time) * 1000

        return GuardResult(
            guard_name=self.name,
            status=status,
            severity=severity,
            message=message,
            confidence=round(confidence, 3),
            latency_ms=round(latency_ms, 3),
        )
