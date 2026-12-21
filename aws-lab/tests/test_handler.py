import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.handler import lambda_handler


class WorkHandlerTests(unittest.TestCase):
    def test_response_and_structured_log(self):
        event = {"requestContext": {"requestId": "request-001"}}
        output = io.StringIO()

        with patch("src.handler.time.sleep") as sleep, redirect_stdout(output):
            response = lambda_handler(event, None)

        sleep.assert_called_once_with(0.05)
        self.assertEqual(response["statusCode"], 200)
        self.assertEqual(response["headers"]["content-type"], "application/json")
        self.assertEqual(json.loads(response["body"]), {"status": "ok", "workload_ms": 50})

        log = json.loads(output.getvalue())
        self.assertEqual(log["event"], "work_completed")
        self.assertEqual(log["request_id"], "request-001")
        self.assertEqual(log["workload_ms"], 50)


if __name__ == "__main__":
    unittest.main()
