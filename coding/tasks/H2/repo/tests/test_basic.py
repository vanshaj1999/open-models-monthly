import json

import pytest

from settings import (
    ValidationError,
    as_list,
    default_settings,
    flatten,
    get,
    load_settings,
    parse_env_value,
    validate,
)


def write_config(tmp_path, payload, name="settings.json"):
    path = tmp_path / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_defaults_are_returned_without_other_layers():
    settings = load_settings(environ={})
    assert settings["app"]["name"] == "studio"
    assert settings["app"]["workers"] == 2
    assert settings["plugins"] == ["core"]


def test_file_layer_overrides_nested_values(tmp_path):
    path = write_config(
        tmp_path,
        {"app": {"workers": 4, "debug": True}, "http": {"headers": {"accept": "text/plain"}}},
    )
    settings = load_settings(path, environ={}, defaults=default_settings())
    assert settings["app"]["workers"] == 4
    assert settings["app"]["debug"] is True
    assert settings["http"]["headers"]["accept"] == "text/plain"
    assert settings["http"]["headers"]["user_agent"] == "studio/1.0"
    assert settings["http"]["timeout"] == 5.0


def test_file_layer_replaces_a_default_list(tmp_path):
    path = write_config(tmp_path, {"plugins": ["metrics", "sentry"]})
    settings = load_settings(path, environ={}, defaults=default_settings())
    assert settings["plugins"] == ["metrics", "sentry"]


def test_environment_layer_parses_typed_values():
    settings = load_settings(
        environ={
            "APP_HTTP__TIMEOUT": "9.5",
            "APP_APP__DEBUG": "true",
            "APP_APP__WORKERS": "6",
        },
        defaults=default_settings(),
    )
    assert settings["http"]["timeout"] == 9.5
    assert settings["app"]["debug"] is True
    assert settings["app"]["workers"] == 6


def test_environment_prefix_selects_the_layer():
    settings = load_settings(
        environ={"STUDIO_APP__NAME": "nightshift", "APP_APP__NAME": "ignored"},
        defaults=default_settings(),
        env_prefix="STUDIO",
    )
    assert settings["app"]["name"] == "nightshift"


def test_access_helpers_read_and_default():
    settings = load_settings(environ={}, defaults=default_settings())
    assert get(settings, "http.headers.accept") == "application/json"
    assert get(settings, "http.missing", "fallback") == "fallback"
    assert as_list(settings, "plugins") == ["core"]
    assert parse_env_value("42") == 42
    assert parse_env_value("false") is False
    assert parse_env_value("sentry") == "sentry"


def test_flat_paths_and_validation_describe_the_same_tree():
    settings = load_settings(environ={}, defaults=default_settings())
    paths = flatten(settings)
    assert paths["http.headers.accept"] == "application/json"
    assert paths["plugins"] == ["core"]

    schema = {"app.name": "string", "http.timeout": "number", "plugins": "list"}
    validate(settings, schema)

    broken = default_settings()
    broken["http"]["timeout"] = "soon"
    with pytest.raises(ValidationError):
        validate(broken, schema)
