import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from make_inner_splits import choose_dev


def test_grouped_dev_is_reproducible_and_exact_size():
    ids = [str(i) for i in range(30)]
    pairs = [{"left": "0", "right": "1"}, {"left": "1", "right": "2"}]
    chosen = choose_dev(ids, pairs)
    assert chosen == choose_dev(ids, pairs)
    assert len(chosen) == 3
    assert len({"0", "1", "2"} & chosen) in (0, 3)


def test_cross_fold_group_and_impossible_target_fail():
    with pytest.raises(ValueError, match="crosses outer fold"):
        choose_dev([str(i) for i in range(10)], [{"left": "0", "right": "outside"}])
    with pytest.raises(ValueError, match="without splitting groups"):
        choose_dev([str(i) for i in range(10)],
                   [{"left": str(i), "right": str(i + 1)} for i in range(9)])
