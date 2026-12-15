import importlib


def test_init_has_version() -> None:
    if 'csvguard':
        mod = importlib.import_module('csvguard')
        assert hasattr(mod, '__version__')
