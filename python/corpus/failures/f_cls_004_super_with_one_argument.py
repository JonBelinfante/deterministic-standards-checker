# python-kind: library
"""A sample that breaks PYT-CLS-004."""

__all__ = ["Holder"]

class Holder(Base):
    """Do the sample."""
    def __init__(self) -> None:
        super(Holder).__init__()
