"""Pipeline orchestrator — runs guards in order with short-circuit or collect-all logic."""

from guardshield.models.schemas import GuardInput, GuardResponse, GuardStatus


class GuardPipeline:
    """Runs an ordered list of guards and returns a unified response."""

    def __init__(self, guards: list, mode: str = "short-circuit") -> None:
        """Initialize pipeline with guards and execution mode.

        Args:
            guards: Ordered list of BaseGuard instances.
            mode: "short-circuit" stops at first FAIL (input guards).
                  "collect-all" runs every guard and reports all failures (output guards).
        """
        self.guards = guards
        self.mode = mode

    def run(self, guard_input: GuardInput) -> GuardResponse:
        """Evaluate input through all guards in order.

        Steps:
        1. Loop through guards in order.
        2. Call evaluate() on each guard.
        3. If mode is "short-circuit" and a guard FAILs:
           - Stop immediately and return blocked response.
        4. If mode is "collect-all":
           - Run every guard regardless of failures.
           - Set allowed=False if any guard failed.
        """
        results: list = []
        any_failed = False

        for guard in self.guards:
            result = guard.evaluate(guard_input)
            results.append(result)

            if result.status == GuardStatus.FAIL:
                any_failed = True
                if self.mode == "short-circuit":
                    return GuardResponse(
                        allowed=False,
                        results=results,
                        final_message=f"Blocked by {result.guard_name}: {result.message}",
                        request_id=guard_input.request_id,
                    )

        return GuardResponse(
            allowed=not any_failed,
            results=results,
            final_message="All guards passed" if not any_failed else "One or more guards failed",
            request_id=guard_input.request_id,
        )
