import copy
import json

from settings import DEFAULT_SETTINGS, deep_merge, default_settings, load_settings


def write_config(tmp_path, payload, name="settings.json"):
    path = tmp_path / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def test_builtin_defaults_survive_a_load(tmp_path):
    before = copy.deepcopy(DEFAULT_SETTINGS)
    path = write_config(
        tmp_path,
        {
            "plugins": ["metrics"],
            "http": {"headers": {"accept": "text/plain"}},
            "features": {"beta": ["one"]},
        },
    )
    first = load_settings(path, environ={})
    assert first["plugins"] == ["metrics"]

    assert DEFAULT_SETTINGS == before
    second = load_settings(environ={})
    assert second["plugins"] == ["core"]
    assert second["http"]["headers"]["accept"] == "application/json"
    assert second["features"]["beta"] == []
    assert second == before


def test_deep_merge_does_not_share_or_change_its_inputs():
    base = {"app": {"name": "a", "tags": ["x"]}, "plugins": ["core"]}
    override = {"app": {"tags": ["y"], "debug": True}, "plugins": ["metrics"]}
    base_before = copy.deepcopy(base)
    override_before = copy.deepcopy(override)

    merged = deep_merge(base, override)
    assert merged["app"]["debug"] is True
    assert base == base_before
    assert override == override_before

    merged["app"]["tags"].append("z")
    merged["plugins"].append("more")
    merged["app"]["name"] = "changed"
    assert base == base_before
    assert override == override_before


def test_environment_list_replaces_the_file_list(tmp_path):
    path = write_config(tmp_path, {"plugins": ["metrics"]})
    settings = load_settings(
        path,
        environ={"APP_PLUGINS": '["sentry", "alerts"]'},
        defaults=default_settings(),
    )
    assert settings["plugins"] == ["sentry", "alerts"]


def test_environment_list_replaces_the_default_list():
    settings = load_settings(
        environ={"APP_PLUGINS": '["sentry"]'},
        defaults=default_settings(),
    )
    assert settings["plugins"] == ["sentry"]
    assert settings["hosts"] == ["localhost"]


def test_second_load_does_not_keep_nested_file_values(tmp_path):
    path = write_config(
        tmp_path,
        {
            "http": {"timeout": 12.5, "headers": {"accept": "text/plain"}},
            "features": {"beta": ["one", "two"]},
        },
    )
    first = load_settings(path, environ={})
    assert first["http"]["timeout"] == 12.5
    assert first["features"]["beta"] == ["one", "two"]

    second = load_settings(environ={})
    assert second["http"]["timeout"] == 5.0
    assert second["http"]["headers"]["accept"] == "application/json"
    assert second["features"]["beta"] == []


def test_loads_with_disjoint_files_do_not_mix(tmp_path):
    first_path = write_config(tmp_path, {"app": {"workers": 8}}, "first.json")
    second_path = write_config(tmp_path, {"app": {"name": "other"}}, "second.json")

    first = load_settings(first_path, environ={})
    second = load_settings(second_path, environ={})

    assert first["app"]["workers"] == 8
    assert first["app"]["name"] == "studio"
    assert second["app"]["workers"] == 2
    assert second["app"]["name"] == "other"


def test_caller_supplied_defaults_are_not_modified():
    mine = {
        "app": {"name": "mine", "workers": 1},
        "plugins": ["base"],
        "extra": {"keep": True},
    }
    before = copy.deepcopy(mine)
    settings = load_settings(
        environ={"APP_PLUGINS": '["env"]'},
        defaults=mine,
    )
    assert mine == before
    assert settings["plugins"] == ["env"]
    assert settings["extra"] == {"keep": True}
