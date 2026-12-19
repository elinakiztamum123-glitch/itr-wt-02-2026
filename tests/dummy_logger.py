import logging
from logging import _Level


class DummyLogger(logging.Logger):
    def __init__(self) -> None:
        super().__init__("dummy")
        self.addHandler(logging.NullHandler())
        self.propagate = False