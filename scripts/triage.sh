#!/usr/bin/env bash
# First-response triage when the service is reported down.
set -euo pipefail
NS="${1:-secure-app}"
echo "== Pods ==";            kubectl -n "$NS" get pods -o wide
echo "== Recent events ==";   kubectl -n "$NS" get events --sort-by=.lastTimestamp | tail -20
echo "== Rollout history =="; kubectl -n "$NS" rollout history deployment/secure-app
echo "== Logs (last 100) =="; kubectl -n "$NS" logs -l app=secure-app --tail=100 --prefix || true
echo "Next: check readiness probes, image pull errors, and NetworkPolicy denials."
