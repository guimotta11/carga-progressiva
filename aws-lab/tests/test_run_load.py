import io
import json
import os
import unittest
from contextlib import redirect_stderr
from subprocess import CompletedProcess
from unittest.mock import patch

import run_load

ARGS = ["--stack-name", "test", "--region", "us-east-2", "--profile", "lab"]
LAB_URL = "https://example123.execute-api.us-east-2.amazonaws.com/lab/work"


class LoadRunnerTests(unittest.TestCase):
    def test_credentials_are_passed_to_k6_without_modifying_parent(self):
        temporary_credentials = json.dumps({
            "AccessKeyId": "fake-access-key",
            "SecretAccessKey": "fake-secret",
            "SessionToken": "fake-session-token",
        })
        with patch.dict(os.environ, {"AWS_SESSION_TOKEN": "parent-token"}):
            with patch("run_load.aws_output", side_effect=[LAB_URL, temporary_credentials]) as aws:
                with patch("run_load.subprocess.run", return_value=CompletedProcess([], 7)) as run:
                    self.assertEqual(run_load.main(ARGS), 7)

            self.assertEqual(os.environ["AWS_SESSION_TOKEN"], "parent-token")

        self.assertIn("--profile", aws.call_args_list[0].args[0])
        child_env = run.call_args.kwargs["env"]
        self.assertEqual(child_env["LAB_URL"], LAB_URL)
        self.assertEqual(child_env["AWS_ACCESS_KEY_ID"], "fake-access-key")
        self.assertEqual(child_env["AWS_SECRET_ACCESS_KEY"], "fake-secret")
        self.assertEqual(child_env["AWS_SESSION_TOKEN"], "fake-session-token")

    def test_invalid_stack_url_stops_before_credentials_or_test(self):
        with patch("run_load.aws_output", return_value="https://example.org") as aws:
            with patch("run_load.subprocess.run") as run, redirect_stderr(io.StringIO()):
                self.assertEqual(run_load.main(ARGS), 1)

        aws.assert_called_once()
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
