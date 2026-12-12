import json
from pathlib import Path
import tempfile
import unittest
import sys
from fixture import ROOT

sys.path.insert(0, str(ROOT / "skills/beautiful-prose/scripts"))
from metrics import claude_result, codex_events, priced, load_rates  # noqa: E402


class Usage(unittest.TestCase):
    def test_codex_usage_and_pricing(self):
        record = {}
        codex_events(
            "none\n"
            + json.dumps(
                dict(
                    type="turn.completed",
                    model="tiny",
                    usage=dict(input_tokens=102, cached_input_tokens=100, output_tokens=4),
                )
            ),
            record,
        )
        self.assertEqual(record["reported_model"], "tiny")
        self.assertEqual(
            priced("tiny", record, {"tiny": dict(input=2, output=5, cached=1)}), 124 / 1_000_000
        )
        self.assertIsNone(priced("tiny", record, {"tiny": dict(input=2, output=5)}))

    def test_claude_envelopes(self):
        result = dict(
            type="result",
            modelUsage={"model-name": {}},
            total_cost_usd=0.1,
            usage=dict(
                input_tokens=3,
                cache_creation_input_tokens=7,
                cache_read_input_tokens=5,
                output_tokens=8,
            ),
        )
        for raw in [result, [{"type": "system"}, result]]:
            record = {}
            self.assertEqual(claude_result(raw, record), result)
            self.assertEqual(record["input_tokens"], 15)
            self.assertEqual(record["cost_usd"], 0.1)
            self.assertEqual(record["reported_model"], "model-name")
        with self.assertRaises(ValueError):
            claude_result([result, result], {})

    def test_rate_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            rates = Path(tmp) / "rates.json"
            for value in [-1, False, "1", float("nan")]:
                rates.write_text(json.dumps({"tiny": dict(input=value, output=5)}))
                with self.assertRaises(ValueError):
                    load_rates(rates)
