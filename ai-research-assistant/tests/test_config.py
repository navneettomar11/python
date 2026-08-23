"""Tests for src.config."""

import importlib

import pytest

from src import config


@pytest.fixture(autouse=True)
def _restore_config_module():
    """Snapshot and restore src.config's globals around each test.

    Tests reload the module after monkeypatching env vars, which mutates
    the shared module object — restore it so other tests/modules that
    import src.config afterward see the real, unmutated values.
    """
    original = vars(config).copy()
    yield
    vars(config).clear()
    vars(config).update(original)


def _reload_with_env(monkeypatch, mocker, env: dict):
    """Reload src.config with the given env vars set (others unset)."""
    mocker.patch("dotenv.load_dotenv")
    for key in [
        "OPENAI_API_KEY",
        "MODEL_NAME",
        "MAX_SERP_RESULTS",
        "MAX_ITERATIONS",
        "TEMPERATURE",
    ]:
        monkeypatch.delenv(key, raising=False)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    importlib.reload(config)
    return config


# ─────────────────────────────────────
# Defaults
# ─────────────────────────────────────
def test_defaults_when_no_env_vars_set(monkeypatch, mocker):
    """Test that sensible defaults are used when nothing is configured."""
    cfg = _reload_with_env(monkeypatch, mocker, {})

    assert cfg.OPENAI_API_KEY is None
    assert cfg.DEFAULT_MODEL_NAME == "gpt-4"
    assert cfg.MAX_SERP_RESULTS == 10
    assert cfg.MAX_ITERATIONS == 8
    assert cfg.DEFAULT_TEMPERATURE == 0.7


# ─────────────────────────────────────
# Overrides
# ─────────────────────────────────────
def test_env_vars_override_defaults(monkeypatch, mocker):
    """Test that every setting can be overridden via environment variables."""
    cfg = _reload_with_env(
        monkeypatch,
        mocker,
        {
            "OPENAI_API_KEY": "sk-test-key",
            "MODEL_NAME": "gpt-4o-mini",
            "MAX_SERP_RESULTS": "5",
            "MAX_ITERATIONS": "3",
            "TEMPERATURE": "0.2",
        },
    )

    assert cfg.OPENAI_API_KEY == "sk-test-key"
    assert cfg.DEFAULT_MODEL_NAME == "gpt-4o-mini"
    assert cfg.MAX_SERP_RESULTS == 5
    assert cfg.MAX_ITERATIONS == 3
    assert cfg.DEFAULT_TEMPERATURE == 0.2


@pytest.mark.parametrize(
    "env_var,attr_name",
    [
        ("MAX_SERP_RESULTS", "MAX_SERP_RESULTS"),
        ("MAX_ITERATIONS", "MAX_ITERATIONS"),
    ],
)
def test_integer_env_vars_are_parsed_as_int(monkeypatch, mocker, env_var, attr_name):
    """Test boundary conditions: numeric env vars must be parsed as int, not str."""
    cfg = _reload_with_env(monkeypatch, mocker, {env_var: "3"})
    assert getattr(cfg, attr_name) == 3
    assert isinstance(getattr(cfg, attr_name), int)


# ─────────────────────────────────────
# Error handling
# ─────────────────────────────────────
def test_non_numeric_max_iterations_raises_value_error(monkeypatch, mocker):
    """Test that a malformed numeric env var fails loudly rather than silently."""
    mocker.patch("dotenv.load_dotenv")
    monkeypatch.setenv("MAX_ITERATIONS", "not-a-number")

    with pytest.raises(ValueError):
        importlib.reload(config)


def test_non_numeric_temperature_raises_value_error(monkeypatch, mocker):
    """Test that a malformed float env var fails loudly rather than silently."""
    mocker.patch("dotenv.load_dotenv")
    monkeypatch.setenv("TEMPERATURE", "not-a-float")

    with pytest.raises(ValueError):
        importlib.reload(config)
