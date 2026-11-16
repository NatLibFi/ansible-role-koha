"""Expose numeric Koha configuration results without private XML payloads."""

import re

from ansible.errors import AnsibleConnectionFailure
from ansible.plugins.action import ActionBase


_FIELDS = {
    "plack_workers",
    "report_sql_max_statement_time_seconds",
    "duplicate_running_reports_per_user_limit",
    "total_running_reports_per_user_limit",
    "total_running_reports_per_instance_limit",
}


class ActionModule(ActionBase):
    _supports_check_mode = True
    _supports_async = False

    def run(self, tmp=None, task_vars=None):
        result = super().run(tmp, task_vars)
        args = dict(self._task.args)
        field = str(args.get("xpath", "")).removeprefix("/yazgfs/config/")
        value = str(args.get("value", ""))
        if field not in _FIELDS or not re.fullmatch(r"[0-9]+", value):
            return dict(result, failed=True, changed=False,
                        msg="Only the five numeric Koha limit settings are supported.")

        no_log, diff = self._task.no_log, self._task.diff
        try:
            # The underlying module can include the whole XML in failure results.
            self._task.no_log = True
            self._task.diff = False
            raw = self._execute_module(
                module_name="community.general.xml", module_args=args,
                task_vars=task_vars, tmp=tmp,
            )
            self._remove_tmp_path(self._connection._shell.tmpdir)
        except AnsibleConnectionFailure:
            return dict(result, unreachable=True, changed=False,
                        msg="Connection lost; XML update outcome is unknown. Verify before retrying.")
        except Exception:
            return dict(result, failed=True, changed=False,
                        msg="XML update could not complete; verify the file before retrying. Private details withheld.")
        finally:
            self._task.no_log = no_log
            self._task.diff = diff

        # This allowlist is the public boundary: never forward raw module output.
        result.update(changed=bool(raw.get("changed", False)),
                      failed=bool(raw.get("failed", False)), field=field, value=value)
        if result["failed"]:
            location = re.search(r"line ([0-9]{1,9}), column ([0-9]{1,9})", str(raw.get("msg", ""))[:4096])
            result["msg"] = (
                "XML update failed at line {}, column {}; file contents hidden.".format(*location.groups())
                if location else "XML update failed; check file existence, permissions and XML. File contents hidden."
            )
        return result
