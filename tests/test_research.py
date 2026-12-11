"""Offline tests for bin/research. No model or network is called."""
import importlib.machinery
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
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


def read(path):
    return Path(path).read_text(encoding="utf-8")


def write(path, text):
    Path(path).write_text(text, encoding="utf-8")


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

# Folders the map names that Git does not track, because the tool creates them.
GENERATED_PATHS = {"sources/"}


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

    def test_place_add_dirs_follows_the_template_marker(self):
        self.assertEqual(research.place_add_dirs(["claude", "-p"], "--add-dir", ["/a"]),
                         ["claude", "--add-dir", "/a", "-p"])
        self.assertEqual(research.place_add_dirs(["py", "wrap.py", "{add_dirs}", "-q"], "--dir", ["/a", "/b"]),
                         ["py", "wrap.py", "--dir", "/a", "--dir", "/b", "-q"])
        self.assertEqual(research.place_add_dirs(["py", "wrap.py", "{add_dirs}"], None, ()), ["py", "wrap.py"])

    def test_video_id_accepts_common_url_shapes(self):
        for url in ["https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10",
                    "https://youtu.be/dQw4w9WgXcQ",
                    "https://www.youtube.com/shorts/dQw4w9WgXcQ",
                    "https://www.youtube.com/live/dQw4w9WgXcQ",
                    "dQw4w9WgXcQ"]:
            self.assertEqual(research.video_id(url), "dQw4w9WgXcQ")
        with self.assertRaises(research.ResearchError):
            research.video_id("https://example.com/video")

    def test_check_quotes_ignores_punctuation_and_catches_fabrication(self):
        transcript = "so you do not need a job queue if your workflow engine persists every step"
        results = research.check_quotes(EXTRACTOR_ANSWER, transcript)
        self.assertEqual([ok for _, ok in results], [True, False])

    def test_check_quotes_matches_whole_words_and_keeps_non_ascii(self):
        transcript = "we concatenate strings\nand say 日本語 is fine"
        results = dict(research.check_quotes(
            'Quote: "cat"\nQuote: "日本語 is"\nQuote: "中文"\nQuote: "..."\nQuote: "strings and say"', transcript))
        self.assertEqual(results, {"cat": False, "日本語 is": True, "中文": False, "...": False,
                                   "strings and say": True})

    def test_unchecked_claims_reports_claims_without_a_quote(self):
        answer = EXTRACTOR_ANSWER.replace('  Quote: "exactly once delivery is guaranteed"\n',
                                          "  Quote: exactly once\n")
        self.assertEqual(research.unchecked_claims(answer), ["Workflow engines guarantee exactly-once delivery."])
        self.assertEqual(research.unchecked_claims(EXTRACTOR_ANSWER), [])
        self.assertEqual(research.unchecked_claims("## Claims\n\nNone.\n"), [])
        numbered = '## Claims\n\n1. **Claim:** A claim.\n   Quote: words\n2) **Claim:** B.\n   Quote: "b"\n'
        self.assertEqual(research.unchecked_claims(numbered), ["A claim."])

    def test_parse_candidate_topics_accepts_dash_variants(self):
        self.assertEqual(research.parse_candidate_topics(EXTRACTOR_ANSWER), [
            ("Durable workflow engines", "When does a workflow engine replace a job queue?"),
            ("Retry semantics", "How do automatic retries interact with side effects?"),
        ])

    def test_add_to_inbox_appends_once_and_keeps_done(self):
        topics = "# Topics\n\n## Ranked\n\n## Inbox\n\n## Done\n\n- Old topic — done\n"
        once = research.add_to_inbox(topics, ["- A — q", "- A — q"])
        self.assertEqual(once.count("- A — q"), 1)
        twice = research.add_to_inbox(once, ["- A — q", "- B — q"])
        self.assertEqual(twice.count("- A — q"), 1)
        self.assertLess(twice.index("- B"), twice.index("## Done"))
        self.assertIn("- Old topic — done", twice)

    def test_listed_names_includes_also_aliases(self):
        proposal = "## Ranked\n\n1. **Caching metrics** — q\n   Also: Cache hit rates, Caching\n\n## Inbox\n"
        self.assertEqual(research.listed_names(proposal), {"caching metrics", "cache hit rates", "caching"})
        self.assertNotIn("caching", research.listed_names("## Ranked\n\n1. **Caching metrics** — q\n"))

    def test_one_sentence_per_line_keeps_quotes_checkable(self):
        text = "First point here. Second one? Yes! [music] Third. version 1.5 stays"
        split = research.one_sentence_per_line(text)
        self.assertEqual(split.splitlines(), ["First point here.", "Second one?", "Yes!", "[music] Third. version 1.5 stays"])
        self.assertTrue(research.check_quotes('Quote: "here. Second one"', split)[0][1])

    def test_map_points_only_to_files_that_exist(self):
        repo_map = read(REPO / "AGENTS.md")
        self.assertLessEqual(len(repo_map.splitlines()), 40, "keep the AGENTS.md map short")
        for path in re.findall(r"`([A-Za-z][\w./-]*)`", repo_map):
            if "<" in path or not re.search(r"[./]", path) or path in GENERATED_PATHS:
                continue
            self.assertTrue((REPO / path).exists(), f"AGENTS.md points to a missing file: {path}")

    def test_strip_outer_fence(self):
        self.assertEqual(research.strip_outer_fence("```markdown\n# Topics\n```"), "# Topics")
        self.assertEqual(research.strip_outer_fence("# Topics\n\n```x\ny\n```"), "# Topics\n\n```x\ny\n```")

    def test_write_atomic_leaves_old_file_when_write_fails(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "f.md"
            write(path, "old")
            with self.assertRaises(TypeError):  # the write itself fails, after the temp file exists
                research.write_atomic(path, object())
            self.assertEqual(read(path), "old")
            self.assertEqual(sorted(p.name for p in Path(work).iterdir()), ["f.md"])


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
        write(self.answer, EXTRACTOR_ANSWER)
        url = "https://www.youtube.com/watch?v=abcdefghijk"
        self.run_cmd(research.cmd_ingest, urls=[url], refresh=False)

        findings = read(self.tmp / "findings/videos/abcdefghijk.md")
        self.assertIn("Extracted: ", findings)
        self.assertIn("via fake (m1)", findings)
        self.assertIn("1 of 2 quotes found", findings)
        self.assertIn('not found: "exactly once delivery is guaranteed"', findings)
        self.assertNotIn("no checkable quote", findings)
        self.assertIn("\nInbox: added\n", findings)

        prompt = read(self.prompt_log)
        self.assertIn("# Shared research rules", prompt)
        self.assertIn("# Extractor", prompt)
        self.assertIn("persists every step the retries", prompt)

        topics = read(self.tmp / "TOPICS.md")
        self.assertIn("- Durable workflow engines — When does", topics)
        self.assertIn("([abcdefghijk](findings/videos/abcdefghijk.md))", topics)

        out = self.run_cmd(research.cmd_ingest, urls=[url], refresh=False)
        self.assertIn("skip abcdefghijk", out)
        self.assertEqual(read(self.tmp / "TOPICS.md"), topics)

    def test_ingest_downloads_by_bare_id_and_reports_unquoted_claims(self):
        write(self.answer, EXTRACTOR_ANSWER.replace('"exactly once delivery is guaranteed"', "exactly once"))
        self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertTrue((self.tmp / "sources/transcript_abcdefghijk.txt").exists())
        self.assertEqual([p.name for p in (self.tmp / "sources").iterdir()], ["transcript_abcdefghijk.txt"])
        findings = read(self.tmp / "findings/videos/abcdefghijk.md")
        self.assertIn("1 of 1 quotes found", findings)
        self.assertIn("1 claims have no checkable quote", findings)

    def test_failed_download_leaves_no_cached_transcript(self):
        os.environ["FAKE_TRANSCRIPT_FAIL_PARTWAY"] = "1"  # writes part of the file, then exits 1
        try:
            with self.assertRaises(research.ResearchError) as caught:
                research.fetch_transcript(self.tmp, "abcdefghijk")
        finally:
            del os.environ["FAKE_TRANSCRIPT_FAIL_PARTWAY"]
        self.assertIn("connection reset", str(caught.exception))
        self.assertEqual(list((self.tmp / "sources").iterdir()), [])
        vid, _, text = research.fetch_transcript(self.tmp, "abcdefghijk")
        self.assertIn("persists every step", text)

    def test_ingest_checks_the_inbox_before_calling_the_agent(self):
        write(self.tmp / "TOPICS.md", "# Topics\n\n## Ranked\n")
        with self.assertRaises(research.ResearchError):
            self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertFalse(self.prompt_log.exists())
        self.assertFalse((self.tmp / "findings/videos/abcdefghijk.md").exists())

    def test_ingest_retry_finishes_a_missing_inbox_update_without_the_agent(self):
        (self.tmp / "findings/videos").mkdir(parents=True)
        write(self.tmp / "findings/videos/abcdefghijk.md", "# Video abcdefghijk\n\n" + EXTRACTOR_ANSWER)
        out = self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertIn("added 2 pending topics", out)
        self.assertFalse(self.prompt_log.exists())
        self.assertIn("- Retry semantics — How do", read(self.tmp / "TOPICS.md"))

    def test_retry_after_a_failed_inbox_update_on_refresh_adds_the_new_topics(self):
        write(self.answer, EXTRACTOR_ANSWER)
        self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        write(self.answer, EXTRACTOR_ANSWER.replace("Retry semantics", "Idempotency keys"))
        real_update = research.update_inbox

        def failing_update(root, lines):
            raise OSError("disk full")

        research.update_inbox = failing_update
        try:
            with self.assertRaises(OSError):
                self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=True)
        finally:
            research.update_inbox = real_update
        self.assertIn("\nInbox: pending\n", read(self.tmp / "findings/videos/abcdefghijk.md"))
        self.prompt_log.unlink()

        out = self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertIn("added 2 pending topics", out)
        self.assertFalse(self.prompt_log.exists())
        self.assertIn("- Idempotency keys — How do", read(self.tmp / "TOPICS.md"))
        self.assertIn("\nInbox: added\n", read(self.tmp / "findings/videos/abcdefghijk.md"))
        out = self.run_cmd(research.cmd_ingest, urls=["abcdefghijk"], refresh=False)
        self.assertIn("use --refresh to redo", out)

    def test_concurrent_inbox_update_waits_for_the_lock_and_keeps_both_topics(self):
        # Runs the platform's own lock: flock on Unix, msvcrt on Windows.
        child = (
            "import importlib.machinery, importlib.util, sys\n"
            "loader = importlib.machinery.SourceFileLoader('research', sys.argv[1])\n"
            "spec = importlib.util.spec_from_loader('research', loader)\n"
            "research = importlib.util.module_from_spec(spec); loader.exec_module(research)\n"
            "from pathlib import Path\n"
            "print('ready', flush=True)\n"
            "research.update_inbox(Path(sys.argv[2]), ['- Child topic — q'])\n"
        )
        with research.topics_lock(self.tmp):
            proc = subprocess.Popen([sys.executable, "-c", child, str(REPO / "bin" / "research"), str(self.tmp)],
                                    stdout=subprocess.PIPE, text=True)
            # Wait until the child is about to update, so a slow start cannot
            # make an unlocked update look like one that waited.
            self.assertEqual(proc.stdout.readline().strip(), "ready")
            time.sleep(0.5)
            self.assertIsNone(proc.poll(), "the second run must wait while the lock is held")
            topics = self.tmp / "TOPICS.md"
            write(topics, research.add_to_inbox(read(topics), ["- Parent topic — q"]))
        self.assertEqual(proc.wait(timeout=10), 0)
        proc.stdout.close()
        final = read(self.tmp / "TOPICS.md")
        self.assertIn("- Parent topic — q", final)
        self.assertIn("- Child topic — q", final)

    def test_rank_writes_proposal_and_warns_on_dropped_topics_and_bad_links(self):
        (self.tmp / "findings/videos").mkdir(parents=True)
        write(self.tmp / "findings/videos/abcdefghijk.md", "# Video abcdefghijk\n")
        write(self.tmp / "TOPICS.md",
              "# Topics\n\n## Ranked\n\n## Inbox\n\n"
              "- Durable workflow engines — q ([abcdefghijk](findings/videos/abcdefghijk.md))\n"
              "- Retry semantics — q ([abcdefghijk](findings/videos/abcdefghijk.md))\n"
              "- Retry — q ([abcdefghijk](findings/videos/abcdefghijk.md))\n\n## Done\n")
        write(self.answer,
              "```markdown\n# Topics\n\n## Ranked\n\n1. **Durable workflow engines** — q\n"
              "   Sources: [abcdefghijk](findings/videos/abcdefghijk.md), [zzz](findings/videos/zzz.md)\n"
              "2. **Retry semantics** — q\n\n"
              "## Inbox\n\n## Done\n```")
        out = self.run_cmd(research.cmd_rank)
        proposed = read(self.tmp / "TOPICS.proposed.md")
        self.assertTrue(proposed.startswith("<!-- research rank: based on TOPICS.md sha256 "))
        self.assertIn("warning: topic dropped: Retry\n", out)
        self.assertNotIn("topic dropped: Retry semantics", out)
        self.assertIn("warning: link to a missing file: findings/videos/zzz.md", out)
        self.assertIn("## findings/videos/abcdefghijk.md", read(self.prompt_log))

        self.run_cmd(research.cmd_accept)
        accepted = read(self.tmp / "TOPICS.md")
        self.assertTrue(accepted.startswith("# Topics"))
        self.assertEqual(accepted, proposed.split("\n", 1)[1])
        self.assertFalse((self.tmp / "TOPICS.proposed.md").exists())

    def test_accept_refuses_a_proposal_when_topics_changed(self):
        write(self.answer, "# Topics\n\n## Ranked\n\n## Inbox\n\n## Done\n")
        self.run_cmd(research.cmd_rank)
        research.update_inbox(self.tmp, ["- New topic — q"])
        with self.assertRaises(research.ResearchError) as caught:
            self.run_cmd(research.cmd_accept)
        self.assertIn("changed after this proposal", str(caught.exception))
        self.assertTrue((self.tmp / "TOPICS.proposed.md").exists())
        self.assertIn("- New topic — q", read(self.tmp / "TOPICS.md"))

    def test_rank_sends_goals_first(self):
        write(self.tmp / "GOALS.md", "# Goals\n\nShip the thing.\n")
        write(self.answer, "# Topics\n\n## Ranked\n\n## Inbox\n\n## Done\n")
        self.run_cmd(research.cmd_rank)
        prompt = read(self.prompt_log)
        self.assertLess(prompt.index("Ship the thing."), prompt.index("## TOPICS.md"))

    def test_ask_runs_in_repo_with_extra_dirs_after_a_wrapper_script_and_saves(self):
        other = self.tmp / "other-project"
        other.mkdir()
        fake = self.config["runners"]["fake"]
        fake["navigate"] = fake["command"] + ["{add_dirs}", "--model", "{model}"]
        fake["add_dir_flag"] = "--add-dir"
        write(self.answer, "# Applied\n\nDo less.\n")
        seen = {}
        real_execute = research.execute

        def spy(argv, prompt, cwd, output_file, label, runner):
            seen.update(argv=argv, cwd=cwd)
            return real_execute(argv, prompt, cwd, output_file, label, runner)

        research.execute = spy
        try:
            self.run_cmd(research.cmd_ask, question="What applies?", dir=[str(other)],
                         save="findings/applied/x.md")
        finally:
            research.execute = real_execute
        self.assertEqual(seen["cwd"], self.tmp)
        self.assertEqual(seen["argv"], [sys.executable, str(TESTS / "fake_agent.py"),
                                        "--add-dir", str(other.resolve()), "--model", "m1"])
        self.assertIn("You may also read these folders", read(self.prompt_log))
        saved = read(self.tmp / "findings/applied/x.md")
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

    def test_runner_timeout_is_a_research_error(self):
        self.config["runners"]["fake"]["command"] = [sys.executable, "-c", "import time; time.sleep(5)"]
        original = research.AGENT_TIMEOUT_SECONDS
        research.AGENT_TIMEOUT_SECONDS = 0.2
        try:
            with self.assertRaises(research.ResearchError) as caught:
                research.run_agent(self.tmp, self.config, "fake", "extractor", "x")
        finally:
            research.AGENT_TIMEOUT_SECONDS = original
        self.assertIn("timed out", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
