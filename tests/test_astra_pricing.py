import json

import pytest

from freehand.runtime.agent import PRICING, recovered_astra_cost


def test_astra_63_prices():
    rate = PRICING["gpt-6.3-astra"]
    assert rate["input"] * 1e6 == pytest.approx(8)
    assert rate["cached_input"] * 1e6 == pytest.approx(0.4)
    assert rate["cache_write"] * 1e6 == pytest.approx(10)
    assert rate["output"] * 1e6 == pytest.approx(40)


def test_recover_astra_cost_from_complete_journal(tmp_path):
    log = tmp_path / "log"
    log.mkdir()
    journal = log / "journal.jsonl"
    row = dict(kind="model_call", request_model="gpt-6.3-astra", input_tokens=100_000,
               cached_tokens=80_000, cache_write_tokens=10_000, output_tokens=1_000, cost_usd=None)
    journal.write_text(json.dumps(row) + "\n", encoding="utf-8")
    meta = dict(row, cost_known=False, model_calls=1)
    assert recovered_astra_cost(tmp_path, meta) == pytest.approx(0.252)
    assert recovered_astra_cost(tmp_path, dict(meta, model_calls=2)) is None
    assert recovered_astra_cost(tmp_path, dict(meta, cost_known=True)) is None
    assert json.loads(journal.read_text(encoding="utf-8"))["cost_usd"] is None


def test_recover_long_context_per_call(tmp_path):
    log = tmp_path / "log"
    log.mkdir()
    row = dict(kind="model_call", request_model="gpt-6.3-astra", input_tokens=300_000,
               cached_tokens=200_000, cache_write_tokens=0, output_tokens=1000, cost_usd=None)
    (log / "journal.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
    assert recovered_astra_cost(tmp_path, dict(row, cost_known=False, model_calls=1)) == pytest.approx(1.82)
