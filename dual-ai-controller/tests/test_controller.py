import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import controller as c

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.dir = Path(self.temp.name)
        self.task = c.load_task(c.BASE/"examples/pilot.json")
    def tearDown(self):
        self.temp.cleanup()
    def run_fixture(self, scenario):
        p = c.MockProvider(scenario)
        rd, result = c.run_task(self.task, p, self.dir, "mock")
        return p, rd, result
    def test_pass(self):
        p, rd, s = self.run_fixture("pass")
        self.assertEqual(p.calls, ["codex", "claude"])
        self.assertEqual(s["status"], "AWAITING_HUMAN_APPROVAL")
        self.assertIsNone(s["approval"])
        self.assertEqual(c.read_json(rd/"state.json"), s)
    def test_revision(self):
        p, rd, s = self.run_fixture("revise")
        self.assertEqual(p.calls, ["codex","claude","codex","claude"])
        self.assertEqual(s["status"], "AWAITING_HUMAN_APPROVAL")
        self.assertIn("Revised", s["proposal"])
    def test_max_revision(self):
        p, _, s = self.run_fixture("repeat-revise")
        self.assertEqual(len(p.calls),4)
        self.assertEqual(s["status"], "BLOCKED")
    def test_block(self):
        _, rd, s = self.run_fixture("block")
        self.assertEqual(s["status"], "BLOCKED")
        with self.assertRaises(c.BridgeError):
            c.approve_run(rd,"wrong",True)
    def test_malformed(self):
        _, _, s = self.run_fixture("malformed")
        self.assertEqual(s["status"], "BLOCKED")
    def test_failure(self):
        p, _, s = self.run_fixture("failure")
        self.assertEqual(len(p.calls),2)
        self.assertEqual(s["status"],"BLOCKED")
        self.assertIn("outage",s["error"])
    def test_approves_mock_not_live(self):
        _, rd, s = self.run_fixture("pass")
        approved = c.approve_run(rd,s["artifact_sha256"],True)
        self.assertEqual(approved["status"],"MOCK_APPROVED_TEXT_ONLY")
        self.assertTrue(approved["approval"]["simulated"])
        with self.assertRaises(c.BridgeError):
            c.approve_run(rd,s["artifact_sha256"],True)
    def test_approval_requires_ack(self):
        _, rd, s = self.run_fixture("pass")
        with self.assertRaises(c.BridgeError):
            c.approve_run(rd,s["artifact_sha256"],False)
    def test_approval_rejects_wrong_hash(self):
        _, rd, s = self.run_fixture("pass")
        with self.assertRaises(c.BridgeError):
            c.approve_run(rd,"0"*64,True)
    def test_approval_rejects_modified_proposal(self):
        _, rd, s = self.run_fixture("pass")
        s["proposal"] += " tampered"
        c.atomic_json(rd/"state.json",s)
        with self.assertRaises(c.BridgeError):
            c.approve_run(rd,s["artifact_sha256"],True)
    def test_approval_rejects_modified_task(self):
        _, rd, s = self.run_fixture("pass")
        s["task"]["objective"] += " tampered"
        c.atomic_json(rd/"state.json",s)
        with self.assertRaises(c.BridgeError):
            c.approve_run(rd,s["artifact_sha256"],True)
    def test_duplicate_runs_isolated(self):
        _, a, _ = self.run_fixture("pass")
        _, b, _ = self.run_fixture("pass")
        self.assertNotEqual(a,b)
    def test_invalid_task_id(self):
        self.task["id"]="../secret"
        f=self.dir/"task.json"
        c.atomic_json(f,self.task)
        with self.assertRaises(c.BridgeError):
            c.load_task(f)
    def test_secret_heuristic(self):
        self.task["context"]="sk-ant-"+("X"*20)
        f=self.dir/"task.json"
        c.atomic_json(f,self.task)
        with self.assertRaises(c.BridgeError):
            c.load_task(f)
    def test_bad_review_schema(self):
        with self.assertRaises(c.BridgeError):
            c.parse_review('{"verdict":"APPROVE","findings":[],"summary":"x"}')
    def test_revise_needs_findings(self):
        with self.assertRaises(c.BridgeError):
            c.parse_review('{"verdict":"REVISE","findings":[],"summary":"x"}')
    def test_env_credentials_removed(self):
        with patch.dict(os.environ,{"OPENAI_API_KEY":"test-only","ANTHROPIC_API_KEY":"test-only","GH_TOKEN":"test-only","CUSTOM_API_KEY":"test-only","OPENAI_BASE_URL":"test-only"},clear=False):
            env=c.clean_env()
            for name in ("OPENAI_API_KEY","ANTHROPIC_API_KEY","GH_TOKEN","CUSTOM_API_KEY","OPENAI_BASE_URL"):
                self.assertNotIn(name,env)
    def test_prompt_contains_same_task_hash(self):
        h=c.digest(self.task)
        for phase in ("propose","review","revise"):
            self.assertIn(h,c.prompt_for(phase,self.task,"proposal",{"verdict":"REVISE"}))
    def test_no_model_exec_in_mock(self):
        with patch("controller.capture",side_effect=AssertionError("No process call allowed")):
            _, _, s = self.run_fixture("pass")
            self.assertEqual(s["status"],"AWAITING_HUMAN_APPROVAL")
    def test_missing_cli_doctor(self):
        with patch("controller.shutil.which",return_value=None):
            d=c.doctor()
            self.assertFalse(d["live_ready"])
    def test_live_guard_prevents_calls(self):
        import sys
        with patch.object(sys,"argv",["controller.py","run",str(c.BASE/"examples/pilot.json"),"--live"]), patch("controller.LiveProvider",side_effect=AssertionError("Should not call")):
            self.assertEqual(c.main(),2)
    def test_live_requires_both_auth(self):
        import sys
        with patch.object(sys,"argv",["controller.py","run",str(c.BASE/"examples/pilot.json"),"--live","--confirm-provider-sharing"]), patch("controller.doctor",return_value={"live_ready":False}), patch("controller.LiveProvider",side_effect=AssertionError("Should not call")):
            self.assertEqual(c.main(),2)

if __name__ == "__main__":
    unittest.main()
