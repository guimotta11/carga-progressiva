import http from 'k6/http';
import { check } from 'k6';
import { Endpoint, SignatureV4 } from 'https://jslib.k6.io/aws/0.14.0/signature.js';

export const options = {
  scenarios: {
    progressive: {
      executor: 'ramping-arrival-rate',
      startRate: 1,
      timeUnit: '1s',
      preAllocatedVUs: 10,
      maxVUs: 20,
      stages: [
        { target: 2, duration: '5s' },
        { target: 2, duration: '10s' },
        { target: 5, duration: '5s' },
        { target: 5, duration: '10s' },
        { target: 10, duration: '5s' },
        { target: 10, duration: '10s' },
        { target: 0, duration: '5s' },
      ],
      gracefulStop: '5s',
    },
  },
  thresholds: {
    'http_req_failed{phase:load}': ['rate<0.01'],
    'http_req_duration{phase:load}': ['p(95)<1000'],
    checks: ['rate>0.99'],
    dropped_iterations: ['count==0'],
  },
};

const endpointPattern = /^(https:\/\/[a-z0-9]+\.execute-api\.([a-z0-9-]+)\.amazonaws\.com(?:\.cn)?)\/lab\/work$/;

http.setResponseCallback(http.expectedStatuses(200));

function isWorkResponse(response) {
  if (response.status !== 200) {
    return false;
  }

  try {
    return response.json('status') === 'ok' && response.json('workload_ms') === 50;
  } catch (_) {
    return false;
  }
}

function getWork(request, phase) {
  return http.get(request.url, {
    headers: request.headers,
    redirects: 0,
    timeout: '5s',
    tags: { name: 'GET /work', phase },
  });
}

export function setup() {
  const match = endpointPattern.exec(__ENV.LAB_URL || '');
  if (!match) {
    throw new Error('Run using run_load.py and the WorkUrl from your AWS lab stack.');
  }

  if (!__ENV.AWS_ACCESS_KEY_ID || !__ENV.AWS_SECRET_ACCESS_KEY) {
    throw new Error('AWS credentials are required. Run using run_load.py.');
  }

  const signer = new SignatureV4({
    service: 'execute-api',
    region: match[2],
    credentials: {
      accessKeyId: __ENV.AWS_ACCESS_KEY_ID,
      secretAccessKey: __ENV.AWS_SECRET_ACCESS_KEY,
      sessionToken: __ENV.AWS_SESSION_TOKEN || undefined,
    },
    uriEscapePath: true,
    applyChecksum: false,
  });

  // This signature is reused within the short test window.
  const signed = signer.sign({
    method: 'GET',
    endpoint: new Endpoint(match[1]),
    path: '/lab/work',
    headers: {},
    body: null,
  });

  const request = { url: signed.url, headers: signed.headers };
  const probe = getWork(request, 'preflight');
  if (!isWorkResponse(probe)) {
    throw new Error('Preflight failed (HTTP ' + probe.status + '). Check the stack and IAM permissions.');
  }

  return request;
}

export default function (request) {
  const response = getWork(request, 'load');
  check(response, { 'valid workload response': isWorkResponse });
}
