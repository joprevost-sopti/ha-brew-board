import pytest

from custom_components.brew_board.brewing import abv


@pytest.mark.parametrize(
    ("og", "fg", "expected"),
    [
        (1.046, 1.004, 5.5),
        (1.036, 1.021, 2.0),
        (1.05, 1.05, 0.0),
        (None, 1.0, None),
        (1.05, None, None),
        (1.0, 1.0, None),
        (1.01, 1.05, None),
    ],
)
def test_abv(og, fg, expected):
    assert abv(og, fg) == expected
