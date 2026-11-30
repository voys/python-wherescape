import pytest

import wherescape.wherescape as ws_module
from wherescape.wherescape import WhereScape, odbc_value


@pytest.mark.parametrize(
    ("value", "quoted"),
    [
        ("ab+cd", "{ab+cd}"),  # psqlODBC would turn an unquoted + into a space
        ("a;b", "{a;b}"),  # an unquoted ; would end the value
        ("a}b", "{a}}b}"),  # a closing brace is doubled inside the braces
        ("{ab}", "{{ab}}}"),
        ("plain", "{plain}"),
    ],
)
def test_odbc_value_wraps_in_braces(value, quoted):
    assert odbc_value(value) == quoted


@pytest.mark.parametrize("value", [None, ""])
def test_odbc_value_leaves_a_missing_value_as_it_was(value):
    assert odbc_value(value) == value


def test_connection_strings_quote_the_passwords(monkeypatch, tmp_path):
    monkeypatch.setattr(ws_module, "initialise_wherescape_logging", lambda ws: None)
    monkeypatch.delenv("WSL_LOAD_SCHEMA", raising=False)
    env = {
        "WSL_WORKDIR": str(tmp_path),
        "WSL_META_DSN": "meta",
        "WSL_META_USER": "meta_user",
        "WSL_META_PWD": "m+1;x",
        "WSL_TGT_DSN": "tgt",
        "WSL_TGT_USER": "tgt_user",
        "WSL_TGT_PWD": "t+2}",
        "WSL_SRC_DSN": "src",
        "WSL_SRC_USER": "src_user",
        "WSL_SRC_PWD": "s+3",
    }
    for name, value in env.items():
        monkeypatch.setenv(name, value)

    ws = WhereScape()

    assert ws.meta_db_connection_string == "DSN=meta;UID=meta_user;PWD={m+1;x}"
    assert ws.target_db_connection_string == "DSN=tgt;UID=tgt_user;PWD={t+2}}};sslmode=prefer"
    assert ws.source_db_connection_string == "DSN=src;UID=src_user;PWD={s+3};sslmode=prefer"
