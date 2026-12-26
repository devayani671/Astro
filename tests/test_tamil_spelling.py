"""Every Tamil word the site can show, on any day or for any chart, is spelt right.

If this fails with an "unknown word", check its spelling. If it is right,
add it to tests/tamil_words.txt (one word per line); if not, fix the
sentence that produced it. See tests/tamil_check.py for how the text is made.
"""
from tests.tamil_check import all_texts, known_words, problems


def test_all_tamil_text_is_spelt_right():
    found = problems(all_texts(), known_words())
    report = {kind: sorted(items) for kind, items in found.items() if items}
    assert not report, report
