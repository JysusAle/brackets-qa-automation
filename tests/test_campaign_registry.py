import csv
from pathlib import Path

from campaign_suites import GROUPS
from run_campaign import HANDLERS


def test_every_matrix_case_belongs_to_one_suite():
    root = Path(__file__).resolve().parents[1]
    with (root / "results/test_cases.csv").open(encoding="utf-8-sig", newline="") as stream:
        matrix = {row["id"] for row in csv.DictReader(stream)}
    ids = [case for group in GROUPS.values() for case in group.split()]
    assert len(ids) == len(set(ids)) == len(matrix) == 86
    assert set(ids) == matrix
    assert HANDLERS.keys() <= matrix
    assert all(callable(handler) for handler in HANDLERS.values())
