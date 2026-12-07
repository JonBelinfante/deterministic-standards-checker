# python-kind: library
"""A broad catch that raises again."""

__all__ = ["run"]

def run(job: object) -> None:
    """Run a job.

    Args:
        job: The job.
    """
    try:
        job.go()
    except Exception:
        job.mark_failed()
        raise
