import shutil

import pytest
from may_go_live import DECIDES_A_MARK, ROOT, decide, fingerprint

ROW = "| 2026-12-30 | 2.0.0 | {} | 42 x 3 | 0% | {}% | 0% | 0% | claude | {} |\n"


@pytest.mark.parametrize(("board", "ok", "says"), [
    (ROW.format("gem", 10, "abc"), True, "over the 5% line"),
    (ROW.format("gem", 4, "abc"), True, "under the 5% line"),
    (ROW.format("gem", 16, "abc"), False, "missed 16%"),
    (ROW.format("gem", 0, "old"), False, "has not taken the exam"),      # same version number, other code
    (ROW.format("gem", 0, "-"), False, "has not taken the exam"),        # a score from before there were fingerprints
    (ROW.format("haiku", 0, "abc"), False, "has not taken the exam"),    # nor another model's
    (ROW.format("gem", 0, "abc") + ROW.format("gem", 19, "abc"), False, "missed 19%")])  # the newest score counts
def test_only_examined_code_under_the_line_goes_live(board, ok, says):
    decision, reason = decide(board, "abc", "gem")
    assert decision is ok and says in reason


@pytest.mark.parametrize("pattern", DECIDES_A_MARK)
def test_one_changed_letter_needs_a_new_exam(tmp_path, pattern):
    for folder in ("plugin", "service"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    before = fingerprint(tmp_path)
    assert before == fingerprint()                                       # the same files, wherever they are
    (tmp_path / "service/README.md").write_text("Docs decide no mark.")
    assert before == fingerprint(tmp_path)
    file = next(iter(sorted(tmp_path.glob(pattern))))
    file.write_text(file.read_text() + "x")
    assert before != fingerprint(tmp_path)
