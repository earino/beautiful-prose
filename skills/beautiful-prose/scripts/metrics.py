"""Local-only measurements. Never retain worker prompts or raw CLI events."""

from collections import Counter
import json
import math
from time import monotonic

VERSION = "0.4.0"
TOKEN_FIELDS = ("input_tokens", "cached_input_tokens", "cache_write_tokens", "output_tokens")


def estimate(text):
    # Approximation for planning only. Include a floor for non-ASCII input.
    return max(math.ceil(len(text) / 3.5), math.ceil(len(text.encode()) / 3))


def load_rates(path):
    if not path:
        return {}
    rates = json.loads(path.read_text())
    if not isinstance(rates, dict):
        raise ValueError("Expected a mapping of model names to token rates")
    for model, prices in rates.items():
        if (
            not isinstance(prices, dict)
            or not {"input", "output"} <= prices.keys()
            or not prices.keys() <= {"input", "cached", "write", "output"}
        ):
            raise ValueError(f"Invalid rates for {model}")
        for value in prices.values():
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                raise ValueError("Prices must be finite nonnegative numbers per million tokens")
    return rates


def priced(model, usage, rates):
    if model not in rates or any(usage.get(key) is None for key in TOKEN_FIELDS):
        return None
    prices = rates[model]
    cached = usage["cached_input_tokens"]
    written = usage["cache_write_tokens"]
    regular = usage["input_tokens"] - cached - written
    if regular < 0 or (cached and "cached" not in prices) or (written and "write" not in prices):
        return None
    return (
        regular * prices["input"]
        + cached * prices.get("cached", 0)
        + written * prices.get("write", 0)
        + usage["output_tokens"] * prices["output"]
    ) / 1_000_000


def codex_events(stdout, record):
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        if event.get("type") in ("thread.started", "turn.started", "turn.completed"):
            if isinstance(event.get("model"), str):
                record["reported_model"] = event["model"]
        if event.get("type") == "turn.completed" and isinstance(event.get("usage"), dict):
            usage = event["usage"]
            record.update(
                input_tokens=usage.get("input_tokens"),
                cached_input_tokens=usage.get("cached_input_tokens"),
                cache_write_tokens=usage.get("cache_write_input_tokens", 0),
                output_tokens=usage.get("output_tokens"),
            )


def claude_result(envelope, record):
    if isinstance(envelope, list):
        results = [e for e in envelope if isinstance(e, dict) and e.get("type") == "result"]
        if len(results) != 1:
            raise ValueError("Expected one Claude result")
        envelope = results[0]
    if not isinstance(envelope, dict) or envelope.get("is_error"):
        raise ValueError("Claude result unavailable")
    models = list(envelope.get("modelUsage") or {})
    if models:
        record["reported_model"] = models[0] if len(models) == 1 else models
    price = envelope.get("total_cost_usd")
    if type(price) in (float, int) and math.isfinite(price) and price >= 0:
        record.update(cost_usd=price, cost_source="CLI estimate")
    usage = envelope.get("usage") or {}
    if "input_tokens" in usage:
        cached = usage.get("cache_read_input_tokens", 0)
        written = usage.get("cache_creation_input_tokens", 0)
        record.update(
            input_tokens=usage["input_tokens"] + cached + written,
            cached_input_tokens=cached,
            cache_write_tokens=written,
            output_tokens=usage.get("output_tokens"),
        )
    return envelope


class Metrics:
    def __init__(self, rates=None, editor_limit=128000, review_limit=None, reserve=20000):
        self.editor_limit = editor_limit
        self.review_limit = review_limit or editor_limit
        self.reserve = reserve
        self.started = monotonic()
        self.rates = rates or {}
        self.calls = []
        self.edits = Counter(proposed=0, applied=0, rejected=0, restored=0)
        self.timings = {}

    def finish_call(self, record, start):
        record["seconds"] = round(monotonic() - start, 4)
        model = record.get("reported_model") or record["requested_model"]
        if isinstance(model, str) and record.get("cost_usd") is None:
            price = priced(model, record, self.rates)
            if price is not None:
                record.update(cost_usd=price, cost_source="user rates")
        self.calls.append(record)

    def report(self):
        def totals(calls):
            result = {}
            for key in (*TOKEN_FIELDS, "cost_usd"):
                values = [c.get(key) for c in calls if c["status"] != "blocked"]
                result[key] = sum(values) if None not in values else None
            return result

        groups = {}
        for call in self.calls:
            groups.setdefault(call["phase"], []).append(call)
        phases = {
            name: dict(
                calls=sum(c["status"] != "blocked" for c in calls),
                seconds=round(sum(c["seconds"] for c in calls), 4),
                totals=totals(calls),
            )
            for name, calls in groups.items()
        }
        return dict(
            wall_seconds=round(monotonic() - self.started, 4),
            phases=phases,
            stages=self.timings,
            calls=self.calls,
            call_count=sum(phase["calls"] for phase in phases.values()),
            edits=dict(self.edits),
            totals=totals(self.calls),
        )
