"""Compatibility alias to case lifecycle implementation."""
import sys

from miletalk.evaluation.cases import topic_lifecycle as _impl

sys.modules[__name__] = _impl
