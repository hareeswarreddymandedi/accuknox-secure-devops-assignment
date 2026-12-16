# SOP — Deploy & incident response

## Deploy
1. Merge to `main`; CI runs secret scan, SAST, IaC scan, image build and
   Trivy gate. A CRITICAL finding blocks the deploy.
2. Jenkins applies `k8s/` manifests and updates the image tag.
3. Verify: `kubectl -n secure-app rollout status deployment/secure-app`,
   then `curl https://secure-app.example.com/health`.

## Service down — first 10 minutes
1. Run `scripts/triage.sh` (pods, events, rollout history, logs).
2. Pods CrashLoopBackOff → read logs, check ConfigMap/Secret references.
3. Pods Pending → check node capacity and resource requests.
4. Running but unreachable → check Service endpoints, Ingress, and
   NetworkPolicy (ingress namespace label).
5. Bad release suspected → `kubectl -n secure-app rollout undo deployment/secure-app`.
6. After recovery: write a short postmortem — timeline, root cause, fix,
   prevention (policy/automation/monitoring change).

## Linux host checks (EC2)
`systemctl status docker`, `journalctl -u docker --since "1 hour ago"`,
`df -h`, `free -m`, `ss -tlnp`, `curl -v localhost:8080/health`.
