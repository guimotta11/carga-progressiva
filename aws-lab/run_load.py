"""Resolve an owned CloudFormation stack and run k6 with AWS credentials."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ENDPOINT_PATTERN = re.compile(
    r"https://[a-z0-9]+\.execute-api\.[a-z0-9-]+\.amazonaws\.com(?:\.cn)?/lab/work"
)


def aws_output(cli, *arguments):
    result = subprocess.run(
        [*cli, *arguments, "--no-cli-pager"],
        check=True, stdout=subprocess.PIPE, text=True,
    )
    return result.stdout.strip()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stack-name", required=True)
    parser.add_argument("--region", required=True)
    parser.add_argument("--profile", help="Optional AWS CLI profile")
    args = parser.parse_args(argv)

    cli = ["aws", "--region", args.region]
    if args.profile:
        cli.extend(["--profile", args.profile])

    try:
        url = aws_output(
            cli, "cloudformation", "describe-stacks",
            "--stack-name", args.stack_name,
            "--query", "Stacks[0].Outputs[?OutputKey=='WorkUrl'].OutputValue | [0]",
            "--output", "text",
        )
        if not ENDPOINT_PATTERN.fullmatch(url):
            raise ValueError("The stack does not contain a valid lab WorkUrl.")

        credentials = json.loads(aws_output(
            cli, "configure", "export-credentials", "--format", "process",
        ))
        if not credentials.get("AccessKeyId") or not credentials.get("SecretAccessKey"):
            raise ValueError("AWS CLI did not return usable credentials.")

        env = os.environ.copy()
        env["LAB_URL"] = url
        env["AWS_ACCESS_KEY_ID"] = credentials["AccessKeyId"]
        env["AWS_SECRET_ACCESS_KEY"] = credentials["SecretAccessKey"]
        env.pop("AWS_SESSION_TOKEN", None)
        if credentials.get("SessionToken"):
            env["AWS_SESSION_TOKEN"] = credentials["SessionToken"]

        result = subprocess.run(
            ["k6", "run", str(ROOT / "k6" / "load.js")],
            cwd=ROOT, env=env,
        )
        return result.returncode
    except subprocess.CalledProcessError as error:
        print(f"AWS CLI command failed (exit {error.returncode}).", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Load test could not start: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
