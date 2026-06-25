"""Workload build layer — generates and freezes the workload bundle.

This package owns the build-time pipeline: profile/world/script/test-chain
generation, topic templating, and answer-spec compilation. Runtime and
review layers consume the frozen WorkloadBundle and must not depend on the
internals here.
"""
