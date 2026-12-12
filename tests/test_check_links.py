"""Tests for check_links.py. No network: every GitHub call is mocked."""
import io
import json
import os
import sys
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from email.message import Message
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import check_links  # noqa: E402

NOW = datetime(2026, 12, 12, tzinfo=timezone.utc)
CUTOFF_2026 = datetime(2026, 1, 1, tzinfo=timezone.utc)


def repo_json(full_name, archived=False, pushed_at="2026-12-10T10:00:00Z", stars=1234):
    return {"full_name": full_name, "archived": archived,
            "pushed_at": pushed_at, "stargazers_count": stars}


def http_error(code, headers=None):
    msg = Message()
    for key, value in (headers or {}).items():
        msg[key] = value
    return urllib.error.HTTPError("https://api.github.com/repos/x/y", code, "err", msg, None)


class FakeGitHub:
    """Stands in for fetch_repo: returns canned JSON or raises canned errors."""

    def __init__(self, answers):
        self.answers = answers
        self.calls = []

    def __call__(self, full_name, token=None):
        self.calls.append((full_name, token))
        answer = self.answers[full_name]
        if isinstance(answer, Exception):
            raise answer
        return answer


class ParseReposTest(unittest.TestCase):
    def test_only_reads_between_markers(self):
        text = ("https://github.com/outside/before\n<!-- list:start -->\n"
                "- [a](https://github.com/owner/one) - x\n<!-- list:end -->\n"
                "https://github.com/outside/after\n")
        self.assertEqual(check_links.parse_repos(text), ["owner/one"])

    def test_whole_text_when_no_markers(self):
        text = "See https://github.com/a/b and https://github.com/c/d."
        self.assertEqual(check_links.parse_repos(text), ["a/b", "c/d"])

    def test_dedupes_case_insensitively_and_keeps_order(self):
        text = ("https://github.com/Owner/Repo https://github.com/x/y "
                "https://github.com/owner/repo/tree/main/docs")
        self.assertEqual(check_links.parse_repos(text), ["Owner/Repo", "x/y"])

    def test_deep_links_and_git_suffix_reduce_to_repo(self):
        text = ("https://github.com/a/b/blob/main/file.py "
                "https://github.com/c/d.git https://github.com/agentsmd/agents.md")
        self.assertEqual(check_links.parse_repos(text), ["a/b", "c/d", "agentsmd/agents.md"])

    def test_profile_links_are_ignored(self):
        self.assertEqual(check_links.parse_repos("https://github.com/someone"), [])


class CheckRepoTest(unittest.TestCase):
    def check(self, answer, name="owner/name", cutoff=CUTOFF_2026):
        return check_links.check_repo(name, cutoff, fetch=FakeGitHub({name: answer}))

    def test_healthy_repo_has_no_problems(self):
        result = self.check(repo_json("owner/name", stars=56131))
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["stars"], 56131)
        self.assertIn("56,131 stars", check_links.format_line(result))
        self.assertTrue(check_links.format_line(result).startswith("OK"))

    def test_archived(self):
        result = self.check(repo_json("owner/name", archived=True))
        self.assertEqual(result["problems"], ["archived"])
        self.assertTrue(check_links.format_line(result).startswith("ARCHIVED"))

    def test_stale_when_last_push_is_before_cutoff(self):
        result = self.check(repo_json("owner/name", pushed_at="2025-09-21T14:37:40Z"))
        self.assertEqual(result["problems"], ["stale: last push 2025-09-21"])

    def test_push_on_cutoff_day_is_not_stale(self):
        result = self.check(repo_json("owner/name", pushed_at="2026-01-01T00:00:00Z"))
        self.assertEqual(result["problems"], [])

    def test_missing_push_date_is_stale(self):
        result = self.check(repo_json("owner/name", pushed_at=None))
        self.assertEqual(result["problems"], ["stale: last push never"])

    def test_moved_when_api_returns_a_new_name(self):
        result = self.check(repo_json("anthropics/claude-cookbooks"),
                            name="anthropics/anthropic-cookbook")
        self.assertEqual(result["problems"], ["moved to anthropics/claude-cookbooks"])
        self.assertTrue(check_links.format_line(result).startswith("MOVED"))

    def test_case_change_alone_is_not_a_move(self):
        result = self.check(repo_json("NirDiamant/GenAI_Agents"), name="nirdiamant/genai_agents")
        self.assertEqual(result["problems"], [])

    def test_several_problems_are_all_reported(self):
        result = self.check(repo_json("new/name", archived=True, pushed_at="2025-01-01T00:00:00Z"),
                            name="old/name")
        self.assertEqual(len(result["problems"]), 3)

    def test_404_is_missing(self):
        result = self.check(http_error(404))
        self.assertEqual(result["problems"], ["missing"])
        self.assertTrue(check_links.format_line(result).startswith("MISSING"))

    def test_other_http_errors_are_reported(self):
        result = self.check(http_error(500))
        self.assertEqual(result["problems"], ["error: HTTP 500"])

    def test_plain_403_is_an_error_not_a_rate_limit(self):
        result = self.check(http_error(403, {"X-RateLimit-Remaining": "12"}))
        self.assertEqual(result["problems"], ["error: HTTP 403"])

    def test_network_failure_is_reported(self):
        result = self.check(urllib.error.URLError("no route to host"))
        self.assertTrue(result["problems"][0].startswith("error:"))

    def test_rate_limit_stops_the_run(self):
        with self.assertRaises(check_links.RateLimited):
            self.check(http_error(403, {"X-RateLimit-Remaining": "0"}))
        with self.assertRaises(check_links.RateLimited):
            self.check(http_error(429))


class FetchRepoTest(unittest.TestCase):
    def fake_response(self, payload):
        resp = mock.MagicMock()
        resp.__enter__.return_value = io.BytesIO(json.dumps(payload).encode())
        return resp

    def test_calls_the_repos_endpoint_with_token(self):
        with mock.patch.object(check_links.urllib.request, "urlopen",
                               return_value=self.fake_response(repo_json("a/b"))) as urlopen:
            data = check_links.fetch_repo("a/b", token="t0ken")
        request = urlopen.call_args[0][0]
        self.assertEqual(request.full_url, "https://api.github.com/repos/a/b")
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.get_header("Authorization"), "Bearer t0ken")
        self.assertEqual(request.get_header("Accept"), "application/vnd.github+json")
        self.assertEqual(data["full_name"], "a/b")

    def test_no_authorization_header_without_token(self):
        with mock.patch.object(check_links.urllib.request, "urlopen",
                               return_value=self.fake_response(repo_json("a/b"))) as urlopen:
            check_links.fetch_repo("a/b")
        self.assertIsNone(urlopen.call_args[0][0].get_header("Authorization"))


class MainTest(unittest.TestCase):
    def run_main(self, argv, answers, env=None):
        fake = FakeGitHub(answers)
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, env or {}, clear=False), \
                redirect_stdout(out), redirect_stderr(err):
            if env is None:
                os.environ.pop("GITHUB_TOKEN", None)
            code = check_links.main(argv, fetch=fake, now=NOW)
        return code, out.getvalue(), err.getvalue(), fake

    def test_all_ok_exits_zero(self):
        code, out, _, _ = self.run_main(["--repo", "a/b", "--repo", "c/d"],
                                        {"a/b": repo_json("a/b"), "c/d": repo_json("c/d")})
        self.assertEqual(code, 0)
        self.assertIn("2 checked, 2 OK, 0 flagged", out)

    def test_flagged_repo_exits_one(self):
        code, out, _, _ = self.run_main(["--repo", "a/b"], {"a/b": repo_json("a/b", archived=True)})
        self.assertEqual(code, 1)
        self.assertIn("1 flagged", out)

    def test_default_cutoff_is_180_days(self):
        # 2026-06-14 is 181 days before NOW, 2026-06-16 is 179 days before.
        answers = {"old/x": repo_json("old/x", pushed_at="2026-06-14T00:00:00Z"),
                   "new/x": repo_json("new/x", pushed_at="2026-06-16T00:00:00Z")}
        code, out, _, _ = self.run_main(["--repo", "old/x", "--repo", "new/x"], answers)
        self.assertEqual(code, 1)
        self.assertIn("no push since 2026-06-15", out)
        self.assertIn("STALE    old/x", out)
        self.assertIn("OK       new/x", out)

    def test_since_overrides_max_age(self):
        answers = {"a/b": repo_json("a/b", pushed_at="2026-02-01T00:00:00Z")}
        code, _, _, _ = self.run_main(["--repo", "a/b", "--since", "2026-01-01"], answers)
        self.assertEqual(code, 0)
        code, _, _, _ = self.run_main(["--repo", "a/b", "--since", "2026-03-01"], answers)
        self.assertEqual(code, 1)

    def test_json_output(self):
        code, out, _, _ = self.run_main(["--repo", "a/b", "--json"], {"a/b": http_error(404)})
        data = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(data["checked"], 1)
        self.assertEqual(data["results"][0]["problems"], ["missing"])

    def test_reads_token_from_environment(self):
        _, _, _, fake = self.run_main(["--repo", "a/b"], {"a/b": repo_json("a/b")},
                                      env={"GITHUB_TOKEN": "abc"})
        self.assertEqual(fake.calls, [("a/b", "abc")])

    def test_rate_limit_exits_two_with_a_hint(self):
        code, _, err, _ = self.run_main(["--repo", "a/b"],
                                        {"a/b": http_error(403, {"X-RateLimit-Remaining": "0"})})
        self.assertEqual(code, 2)
        self.assertIn("GITHUB_TOKEN", err)

    def test_reads_a_markdown_file(self):
        path = ROOT / "tests" / "_tmp_list.md"
        path.write_text("<!-- list:start -->\n- https://github.com/a/b\n<!-- list:end -->\n",
                        encoding="utf-8")
        try:
            code, _, _, fake = self.run_main([str(path)], {"a/b": repo_json("a/b")})
        finally:
            path.unlink()
        self.assertEqual(code, 0)
        self.assertEqual(fake.calls[0][0], "a/b")

    def test_file_without_links_exits_two(self):
        path = ROOT / "tests" / "_tmp_empty.md"
        path.write_text("no links here\n", encoding="utf-8")
        try:
            code, _, err, _ = self.run_main([str(path)], {})
        finally:
            path.unlink()
        self.assertEqual(code, 2)
        self.assertIn("No GitHub repo links", err)


class ReadmeListTest(unittest.TestCase):
    """The README is the product. Keep its list well-formed."""

    def setUp(self):
        self.text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.section = self.text.split("<!-- list:start -->", 1)[1].split("<!-- list:end -->", 1)[0]
        self.entries = [line for line in self.section.splitlines() if line.startswith("- [")]

    def test_list_has_30_unique_repos(self):
        self.assertEqual(len(check_links.parse_repos(self.text)), 30)

    def test_every_entry_links_one_repo_and_says_what_to_read_first(self):
        self.assertEqual(len(self.entries), 30)
        for line in self.entries:
            self.assertIn("**Read first:**", line, line)
            self.assertEqual(len(check_links.parse_repos(line)), 1, line)

    def test_seven_stops_of_at_most_five(self):
        stops = [chunk for chunk in self.section.split("\n## ")[1:]]
        self.assertEqual(len(stops), 7)
        for stop in stops:
            count = sum(1 for line in stop.splitlines() if line.startswith("- ["))
            self.assertTrue(4 <= count <= 5, stop.splitlines()[0])

    def test_excluded_repos_sit_outside_the_markers(self):
        for name in ("microsoft/autogen", "humanlayer/12-factor-agents", "letta-ai/letta"):
            self.assertIn(name, self.text)
            self.assertNotIn(f"https://github.com/{name})", self.section)


if __name__ == "__main__":
    unittest.main()
