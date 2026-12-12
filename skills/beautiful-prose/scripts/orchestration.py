"""Local Zeroshot graphs. Only node names and completion signals enter the engine."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from threading import Event
from concurrent.futures import ThreadPoolExecutor

from workers import WorkerError

EMPTY = {"kind": "record", "fields": {}}
NULL = {"kind": "null"}


def version():
    cli = shutil.which("zeroshot")
    if not cli:
        raise WorkerError("Install @the-open-engine-company/zeroshot@17.8.0 for --backend zeroshot")
    result = subprocess.run([cli, "--version"], capture_output=True, timeout=10)
    if result.returncode or not result.stdout.startswith(b"zeroshot 17."):
        raise WorkerError("Expected The Open Engine Company's Zeroshot 17.x")
    return result.stdout.decode().strip()


def spec(groups, folder):
    nodes = {}

    def step(name):
        nodes[name] = dict(
            kind="script",
            command=[
                sys.executable,
                "-I",
                str(Path(__file__).resolve().with_name("signal_step.py")),
                str(folder),
                name,
                str(os.getpid()),
            ],
        )
        return dict(
            kind="step",
            name=name,
            worker="prose." + name + "@1",
            input=NULL,
            output=NULL,
            inputBindings=[],
            writeBindings=[],
            attempts=1,
        )

    children = []
    for group in groups:
        if isinstance(group, str):
            children.append(step(group))
        else:
            children.append(
                dict(
                    kind="par",
                    name="group" + str(len(children)),
                    state=EMPTY,
                    promotedStatePaths=[],
                    branches=[step(x) for x in group],
                    join=dict(kind="all"),
                )
            )
    children.append(dict(kind="succeed", name="complete", output=NULL, bindings=[]))
    root = dict(kind="seq", name="editorial", state=EMPTY, promotedStatePaths=[], children=children)
    graph = dict(
        profile="openengine.graph.full/v1",
        initialInput=EMPTY,
        policy=dict(policy="policy.native-v2@1", default="deny"),
        root=root,
    )
    return graph, dict(harness="codex", provider="openai", size="host", nodes=nodes)


class Graph:
    """A local script asks the parent to run its worker and waits for acknowledgement."""

    def __init__(self, args, trace, groups):
        self.enabled = args.backend == "zeroshot"
        self.metrics = args.metrics
        self.trace = trace
        self.groups = list(groups)
        self.active = None

    def __enter__(self):
        if not self.enabled:
            return self
        self.tmp = tempfile.TemporaryDirectory(prefix="prose-graph-")
        self.root = Path(self.tmp.name).resolve()
        graph, runtime = spec(self.groups, self.root)
        for name, value in zip(("graph", "runtime", "input"), (graph, runtime, {})):
            (self.root / name).write_text(json.dumps(value))
        self.record = {"steps": []}
        self.trace.append(self.record)
        with (self.root / "events").open("wb") as stream:
            self.proc = subprocess.Popen(
                [
                    "zeroshot",
                    "run",
                    "--title",
                    "Beautiful Prose",
                    "--workspace",
                    "--no-environment",
                    "--graph",
                    "graph",
                    "--runtime-config",
                    "runtime",
                    "--input",
                    "input",
                ],
                cwd=self.root,
                stdin=subprocess.DEVNULL,
                stdout=stream,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
        return self

    def close_step(self):
        if self.active:
            (self.root / (self.active + ".done")).touch()
            self.active = None

    def expect(self, group):
        self.close_step()
        if not self.groups or self.groups.pop(0) != group:
            raise WorkerError("Unexpected Zeroshot stage")
        self.record["steps"].append(group)

    def wait(self, name):
        deadline = time.monotonic() + 45
        while not (self.root / (name + ".start")).exists():
            if self.proc.poll() is not None or time.monotonic() > deadline:
                raise WorkerError("Zeroshot failed to schedule " + name)
            time.sleep(0.05)

    def start(self, name):
        if self.enabled:
            self.expect(name)
            self.wait(name)
            self.active = name

    def parallel(self, jobs):
        self.expect(tuple(jobs))

        def execute(key):
            self.wait(key)
            try:
                value = jobs[key]()
            except BaseException:
                self.metrics.cancel.set()
                (self.root / "abort").touch()
                raise
            (self.root / (key + ".done")).touch()
            return value

        self.metrics.cancel = Event()
        try:
            with ThreadPoolExecutor(max_workers=len(jobs)) as pool:
                try:
                    return dict(zip(jobs, pool.map(execute, jobs)))
                except BaseException:
                    self.metrics.cancel.set()
                    raise
        finally:
            self.metrics.cancel = None

    def __exit__(self, kind, *rest):
        if not self.enabled:
            return
        try:
            if kind:
                return
            self.close_step()
            if self.groups or self.proc.wait(timeout=45):
                raise WorkerError("Incomplete Zeroshot graph")
            events = (self.root / "events").read_text().splitlines()
            try:
                self.record["run_id"] = json.loads(events[0])["runId"]
                status = json.loads(events[-1])["status"]
                if (
                    status["phase"] != "finished"
                    or status["terminalResult"]["status"] != "succeeded"
                ):
                    raise WorkerError("Zeroshot did not succeed")
            except (ValueError, TypeError, IndexError, KeyError) as exc:
                raise WorkerError("Missing Zeroshot completion receipt") from exc
        finally:
            (self.root / "abort").touch()
            if self.proc.poll() is None:
                try:
                    self.proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
                    self.proc.wait()
            self.tmp.cleanup()
