"""The estimates rerun from the released scores equal the stored ones (every row that reads the Epoch Capabilities Index)."""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "papers/p8_frontier/replication"))
X = importlib.import_module("rerun_estimates")


def test_rerun_equals_the_stored_record():
    new, old = X.run()
    assert X.close(new, old) == []
    assert sum(new["lag_primary"]["series"]) == 212
    assert {"follower_L_F", "unrestricted_open", "open_China", "open_United States", "min_jump_records", "epoch_rule_L_E"} == set(new["lag_robustness"])
