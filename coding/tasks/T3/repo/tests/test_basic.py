from flatfile import COLUMNS, Lead, render, render_leads, write_leads

import io


def test_render_includes_a_header_and_the_row():
    text = render([{"name": "Ada", "email": "ada@example.com"}], ["name", "email"])
    assert text == "name,email\nAda,ada@example.com\n"


def test_render_keeps_the_requested_column_order():
    text = render(
        [{"name": "Ada", "email": "ada@example.com", "notes": "vip"}],
        ["email", "name"],
    )
    assert text.splitlines()[0] == "email,name"
    assert text.splitlines()[1] == "ada@example.com,Ada"


def test_missing_values_become_empty_cells():
    text = render([{"name": "Ada"}], ["name", "notes"])
    assert text.splitlines()[1] == "Ada,"


def test_none_values_become_empty_cells():
    text = render([{"name": "Ada", "notes": None}], ["name", "notes"])
    assert text.splitlines()[1] == "Ada,"


def test_lead_objects_use_the_standard_columns():
    leads = [Lead(name="Grace", email="grace@example.com", notes="navy")]
    text = render_leads(leads)
    assert text.splitlines()[0] == ",".join(COLUMNS)
    assert text.splitlines()[1] == "Grace,grace@example.com,navy,"


def test_write_leads_uses_the_given_stream():
    buffer = io.StringIO()
    write_leads([Lead(name="Lin", email="lin@example.com")], buffer)
    assert buffer.getvalue().startswith("name,email,notes,tags\nLin,lin@example.com,,")
