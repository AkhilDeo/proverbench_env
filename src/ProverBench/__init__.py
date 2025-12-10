# ProverBench environment package

def load_environment(*args, **kwargs):
    # Lazy import so tests that only touch dataset/parser
    # don't require verifiers at import time.
    from .ProverBench import load_environment as _load_environment

    return _load_environment(*args, **kwargs)


__all__ = ["load_environment"]