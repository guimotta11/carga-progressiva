"""Provide a small, repeatable workload for the load test."""

import json
import time

WORKLOAD_MS = 50


def lambda_handler(event, _context):
    started = time.perf_counter()
    time.sleep(WORKLOAD_MS / 1000)
    elapsed_ms = round((time.perf_counter() - started) * 1000, 2)

    print(json.dumps({
        "event": "work_completed",
        "request_id": event.get("requestContext", {}).get("requestId"),
        "workload_ms": WORKLOAD_MS,
        "elapsed_ms": elapsed_ms,
    }))

    return {
        "statusCode": 200,
        "headers": {
            "content-type": "application/json",
            "cache-control": "no-store",
        },
        "body": json.dumps({"status": "ok", "workload_ms": WORKLOAD_MS}),
    }
