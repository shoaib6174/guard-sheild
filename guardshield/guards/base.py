from abc import ABC, abstractmethod
from guardshield.models.schemas import GuardInput, GuardResult

class BaseGuard(ABC):
    """
    Every guard must inherit from this base class and implement the evaluate method.
    """
    def __init__(self, fail_closed: bool = False) -> None:
        self.fail_closed = fail_closed

    @property
    @abstractmethod
    def name(self) -> str: 
        """Return the name of the guard, used for logging and reporting purposes."""
        ...

    @abstractmethod
    def evaluate(self, guard_input: GuardInput) -> GuardResult: 
        """Evaluate the guard on the given input and return the result."""
        ...