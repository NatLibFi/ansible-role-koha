"""Privacy-boundary regression tests; run with the Ansible controller Python."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from ansible.errors import AnsibleConnectionFailure
from ansible.plugins.action import ActionBase

spec = importlib.util.spec_from_file_location("koha_conf_xml", Path(__file__).parents[1] / "action_plugins/koha_conf_xml.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
SECRET = "XML_CREDENTIAL_SENTINEL"


class OutputBoundary(unittest.TestCase):
    def action(self, raw=None, error=None):
        a = object.__new__(module.ActionModule)
        a._task = SimpleNamespace(args={"xpath": "/yazgfs/config/plack_workers", "value": "2"}, no_log=False, diff=True)
        a._connection = SimpleNamespace(_shell=SimpleNamespace(tmpdir="fixture"))
        def execute(**kwargs):
            self.assertTrue(a._task.no_log)
            self.assertFalse(a._task.diff)
            if error:
                raise error
            return raw
        a._execute_module = Mock(side_effect=execute)
        a._remove_tmp_path = Mock()
        return a

    def run_action(self, a):
        with patch.object(ActionBase, "run", return_value={}):
            result = a.run(task_vars={})
        self.assertNotIn(SECRET, json.dumps(result))
        self.assertFalse(a._task.no_log)
        self.assertTrue(a._task.diff)
        return result

    def test_success_exposes_status_and_numeric_setting_only(self):
        a = self.action({"changed": True, "msg": SECRET, "diff": SECRET, "stdout": SECRET,
                         "stderr": SECRET, "exception": SECRET, "warnings": [SECRET], "invocation": SECRET})
        result = self.run_action(a)
        self.assertEqual(result, {"changed": True, "failed": False, "field": "plack_workers", "value": "2"})
        a._remove_tmp_path.assert_called_once()

    def test_xml_error_preserves_location_without_document(self):
        result = self.run_action(self.action({"changed": False, "failed": True,
            "msg": f"Bad XML line 12, column 7; tree=<pass>{SECRET}</pass>", "exception": SECRET}))
        self.assertTrue(result["failed"])
        self.assertIn("line 12, column 7", result["msg"])

    def test_partial_change_is_not_hidden(self):
        result = self.run_action(self.action({"changed": True, "failed": True, "msg": SECRET}))
        self.assertTrue(result["changed"])
        self.assertTrue(result["failed"])

    def test_exception_is_sanitized(self):
        result = self.run_action(self.action(error=RuntimeError(SECRET)))
        self.assertTrue(result["failed"])
        self.assertIn("verify", result["msg"])

    def test_connection_loss_remains_unreachable_and_unknown(self):
        result = self.run_action(self.action(error=AnsibleConnectionFailure(SECRET)))
        self.assertTrue(result["unreachable"])
        self.assertIn("unknown", result["msg"])

    def test_non_limit_field_does_not_reach_module(self):
        a = self.action();a._task.args["xpath"] = "/yazgfs/config/password";a._task.args["value"] = SECRET
        self.assertTrue(self.run_action(a)["failed"])
        a._execute_module.assert_not_called()

    def test_non_numeric_value_is_not_echoed(self):
        a = self.action();a._task.args["value"] = SECRET
        self.assertTrue(self.run_action(a)["failed"])
        a._execute_module.assert_not_called()


if __name__ == "__main__":
    unittest.main()
