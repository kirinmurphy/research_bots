"""Offline tests for bin/research. No model or network is called."""
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TESTS = REPO / "tests"


def load_research():
    loader = importlib.machinery.SourceFileLoader("research", str(REPO / "bin" / "research"))
    spec = importlib.util.spec_from_loader("research", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


research = load_research()

EXTRACTOR_ANSWER = """## Summary

The video argues durable workflow engines replace job queues.

## Claims

- **Claim:** A persistent workflow engine removes the need for a job queue.
  Quote: "You do not need a job queue, if your workflow engine persists every step."
  Kind: opinion
  Status: unverified
- **Claim:** Workflow engines guarantee exactly-once delivery.
  Quote: "exactly once delivery is guaranteed"
  Kind: fact
  Status: unverified

## Open questions

- What happens to in-flight steps during a deploy?

## Candidate topics

- Durable workflow engines — When does a workflow engine replace a job queue?
- Retry semantics - How do automatic retries interact with side effects?
"""


class UnitTests(unittest.TestCase):
    def test_resolve_command_substitutes_model_and_output_file(self):
        config = {"runners": {"x": {"command": ["x", "--model", "{model}", "-o", "{output_file}"],
                                    "models": {"default": "small", "prioritizer": "big"}}}}
        self.assertEqual(research.resolve_command(config, "x", "extractor", "/f")[0],
                         ["x", "--model", "small", "-o", "/f"])
        self.assertEqual(research.resolve_command(config, "x", "prioritizer", "/f")[0],
                         ["x", "--model", "big", "-o", "/f"])

    def test_resolve_command_drops_model_flag_when_model_empty(self):
        config = {"runners": {"x": {"command": ["x", "--model", "{model}", "-"], "models": {"default": ""}}}}
        argv, model = research.resolve_command(config, "x", "extractor", "/f")
        self.assertEqual(argv, ["x", "-"])
        self.assertEqual(model, "default")

    def test_resolve_command_rejects_unknown_runner(self):
        with self.assertRaises(research.ResearchError):
            research.resolve_command({"runners": {}}, "nope", "extractor", "/f")

    def test_video_id_accepts_common_url_shapes(self):
        for url in ["https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10",
                    "https://youtu.be/dQw4w9WgXcQ",
                    "https://www.youtube.com/shorts/dQw4w9WgXcQ",
                    "dQw4w9WgXcQ"]:
            self.assertEqual(research.video_id(url), "dQw4w9WgXcQ")
        with self.assertRaises(research.ResearchError):
            research.video_id("https://example.com/video")

    def test_check_quotes_ignores_punctuation_and_catches_fabrication(self):
        transcript = "so you do not need a job queue if your workflow engine persists every step"
        results = research.check_quotes(EXTRACTOR_ANSWER, transcript)
        self.assertEqual([ok for _, ok in results], [True, False])

    def test_parse_candidate_topics_accepts_dash_variants(self):
        self.assertEqual(research.parse_candidate_topics(EXTRACTOR_ANSWER), [
            ("Durable workflow engines", "When does a workflow engine replace a job queue?"),
            ("Retry semantics", "How do automatic retries interact with side effects?"),
        ])

    def test_add_to_inbox_appends_once_and_keeps_done(self):
        topics = "# Topics\n\n## Ranked\n\n## Inbox\n\n## Done\n\n- Old topic — done\n"
        once = research.add_to_inbox(topics, ["- A — q"])
        twice = research.add_to_inbox(once, ["- A — q", "- B — q"])
        self.assertEqual(twice.count("- A — q"), 1)
        self.assertLess(twice.index("- B"), twice.index("## Done"))
        self.assertIn("- Old topic — done", twice)

    def test_one_sentence_per_line_keeps_quotes_checkable(self):
        text = "First point here. Second one? Yes! [music] Third. version 1.5 stays"
        split = research.one_sentence_per_line(text)
        self.assertEqual(split.splitlines(), ["First point here.", "Second one?", "Yes!", "[music] Third. version 1.5 stays"])
        self.assertTrue(research.check_quotes('Quote: "here. Second one"', split)[0][1])

    def test_map_points_only_to_files_that_exist(self):
        repo_map = (REPO / "AGENTS.md").read_text()
        self.assertLessEqual(len(repo_map.splitlines()), 40, "keep the AGENTS.md map short")
        for path in re.findall(r"`([A-Za-z][\w./-]*)`", repo_map):
            if "<" in path or not re.search(r"[./]", path):
                continue
            self.assertTrue((REPO / path).exists(), f"AGENTS.md points to a missing file: {path}")

    def test_strip_outer_fence(self):
        self.assertEqual(research.strip_outer_fence("```markdown\n# Topics\n```"), "# Topics")
        self.assertEqual(research.strip_outer_fence("# Topics\n\n```x\ny\n```"), "# Topics\n\n```x\ny\n```")


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(REPO / "agents", self.tmp / "agents")
        shutil.copy(REPO / "TOPICS.md", self.tmp / "TOPICS.md")
        self.answer = self.tmp / "answer.md"
        self.prompt_log = self.tmp / "prompt.txt"
        os.environ["FAKE_AGENT_OUTPUT"] = str(self.answer)
        os.environ["FAKE_AGENT_PROMPT_LOG"] = str(self.prompt_log)
        self.config = {"runners": {"fake": {
            "command": [sys.executable, str(TESTS / "fake_agent.py")], "models": {"default": "m1"}}}}
        research.TRANSCRIPT_CLI = str(TESTS / "fake_transcript_cli.py")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_cmd(self, func, **kwargs):
        args = types.SimpleNamespace(runner="fake", **kwargs)
        out = io.StringIO()
        with redirect_stdout(out):
            func(args, self.tmp, self.config)
        return out.getvalue()

    def test_ingest_writes_findings_checks_quotes_and_fills_inbox(self):
        self.answer.write_text(EXTRACTOR_ANSWER)
        url = "https://www.youtube.com/watch?v=abcdefghijk"
        self.run_cmd(research.cmd_ingest, urls=[url], refresh=False)

        findings = (self.tmp / "findings/videos/abcdefghijk.md").read_text()
        self.assertIn("Extracted: ", findings)
        self.assertIn("via fake (m1)", findings)
        self.assertIn("1 of 2 quotes found", findings)
        self.assertIn('not found: "exactly once delivery is guaranteed"', findings)

        prompt = self.prompt_log.read_text()
        self.assertIn("# Shared research rules", prompt)
        self.assertIn("# Extractor", prompt)
        self.assertIn("persists every step the retries", prompt)

        topics = (self.tmp / "TOPICS.md").read_text()
        self.assertIn("- Durable workflow engines — When does", topics)
        self.assertIn("([abcdefghijk](findings/videos/abcdefghijk.md))", topics)

        out = self.run_cmd(research.cmd_ingest, urls=[url], refresh=False)
        self.assertIn("skip abcdefghijk", out)
        self.assertEqual((self.tmp / "TOPICS.md").read_text(), topics)

    def test_rank_writes_proposal_and_warns_on_dropped_topics_and_bad_links(self):
        (self.tmp / "findings/videos").mkdir(parents=True)
        (self.tmp / "findings/videos/abcdefghijk.md").write_text("# Video abcdefghijk\n")
        (self.tmp / "TOPICS.md").write_text(
            "# Topics\n\n## Ranked\n\n## Inbox\n\n"
            "- Durable workflow engines — q ([abcdefghijk](findings/videos/abcdefghijk.md))\n"
            "- Retry semantics — q ([abcdefghijk](findings/videos/abcdefghijk.md))\n\n## Done\n"
        )
        self.answer.write_text(
            "```markdown\n# Topics\n\n## Ranked\n\n1. **Durable workflow engines** — q\n"
            "   Sources: [abcdefghijk](findings/videos/abcdefghijk.md), [zzz](findings/videos/zzz.md)\n\n"
            "## Inbox\n\n## Done\n```"
        )
        out = self.run_cmd(research.cmd_rank)
        proposed = (self.tmp / "TOPICS.proposed.md").read_text()
        self.assertTrue(proposed.startswith("# Topics"))
        self.assertIn("warning: topic dropped: Retry semantics", out)
        self.assertIn("warning: link to a missing file: findings/videos/zzz.md", out)
        self.assertIn("## findings/videos/abcdefghijk.md", self.prompt_log.read_text())

        self.run_cmd(research.cmd_accept)
        self.assertEqual((self.tmp / "TOPICS.md").read_text(), proposed)
        self.assertFalse((self.tmp / "TOPICS.proposed.md").exists())

    def test_rank_sends_goals_first(self):
        (self.tmp / "GOALS.md").write_text("# Goals\n\nShip the thing.\n")
        self.answer.write_text("# Topics\n\n## Ranked\n\n## Inbox\n\n## Done\n")
        self.run_cmd(research.cmd_rank)
        prompt = self.prompt_log.read_text()
        self.assertLess(prompt.index("Ship the thing."), prompt.index("## TOPICS.md"))

    def test_ask_runs_in_repo_with_extra_dirs_and_saves(self):
        other = self.tmp / "other-project"
        other.mkdir()
        self.config["runners"]["fake"]["navigate"] = self.config["runners"]["fake"]["command"]
        self.config["runners"]["fake"]["add_dir_flag"] = "--add-dir"
        self.answer.write_text("# Applied\n\nDo less.\n")
        seen = {}
        real_execute = research.execute

        def spy(argv, prompt, cwd, output_file, label, runner):
            seen.update(argv=argv, cwd=cwd)
            return real_execute([a for a in argv if a not in ("--add-dir", str(other.resolve()))],
                                prompt, cwd, output_file, label, runner)

        research.execute = spy
        try:
            self.run_cmd(research.cmd_ask, question="What applies?", dir=[str(other)],
                         save="findings/applied/x.md")
        finally:
            research.execute = real_execute
        self.assertEqual(seen["cwd"], self.tmp)
        self.assertIn(str(other.resolve()), seen["argv"])
        self.assertIn("You may also read these folders", self.prompt_log.read_text())
        saved = (self.tmp / "findings/applied/x.md").read_text()
        self.assertIn("via fake (m1): What applies?", saved)
        self.assertIn("Do less.", saved)

    def test_ask_requires_a_navigate_command(self):
        with self.assertRaises(research.ResearchError) as caught:
            research.run_navigate(self.tmp, self.config, "fake", "q")
        self.assertIn("no 'navigate' command", str(caught.exception))

    def test_failing_runner_reports_its_error(self):
        self.config["runners"]["fake"]["command"] = [sys.executable, "-c", "import sys; sys.exit('boom')"]
        with self.assertRaises(research.ResearchError) as caught:
            research.run_agent(self.tmp, self.config, "fake", "extractor", "x")
        self.assertIn("boom", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
