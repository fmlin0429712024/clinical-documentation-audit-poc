import pytest
from may_go_live import decide

ROW = "| 2026-12-30 | {} | {} | 42 x 3 | 0% | {}% | 0% | 0% | claude |\n"


@pytest.mark.parametrize(("board", "ok", "says"), [
    (ROW.format("2.0.0", "gem", 10), True, "over the 5% line"),
    (ROW.format("2.0.0", "gem", 4), True, "under the 5% line"),
    (ROW.format("2.0.0", "gem", 16), False, "missed 16%"),
    (ROW.format("1.9.0", "gem", 0), False, "has not taken the exam"),       # an old score doesn't count for a new version
    (ROW.format("2.0.0", "haiku", 0), False, "has not taken the exam"),     # nor another model's
    (ROW.format("2.0.0", "gem", 0) + ROW.format("2.0.0", "gem", 19), False, "missed 19%")])  # the newest score counts
def test_only_a_scored_version_under_the_line_goes_live(board, ok, says):
    decision, reason = decide(board, "2.0.0", "gem")
    assert decision is ok and says in reason
