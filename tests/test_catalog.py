import re
from pathlib import Path

import pytest

from app.catalog import CUSTOM_ROLE, PLANS, ROLES, stage_at, total_answers

STATIC = Path(__file__).parent.parent / "app" / "static"


def test_stages_advance_with_answers():
    assert [stage_at("technical", n) for n in range(10)] == [0, 1, 1, 1, 2, 2, 2, 3, 4, 4]


@pytest.mark.parametrize("format_id", PLANS)
def test_length_sets_the_number_of_answers_in_every_format(format_id):
    assert [total_answers(format_id, length) for length in ("short", "standard", "long")] == [5, 9, 12]
    assert [stage_at(format_id, n, "short") for n in range(6)] == [0, 1, 2, 3, 4, 4]
    assert stage_at(format_id, 10, "long") == 3 and stage_at(format_id, 11, "long") == 4


def test_every_role_has_a_colour_and_an_icon():
    """A role without a look would break the setup page."""
    looks = (STATIC / "app.js").read_text().split("const ROLE_LOOKS = {")[1].split("};")[0]
    found = {role: (field, icon) for role, field, icon in re.findall(r'(\w+): \["(\w+)", "(\w+)"\]', looks)}
    assert set(found) == {*ROLES, CUSTOM_ROLE}
    html, css = (STATIC / "index.html").read_text(), (STATIC / "style.css").read_text()
    for field, icon in found.values():
        assert f'id="i-{icon}"' in html and f'[data-field="{field}"]' in css
