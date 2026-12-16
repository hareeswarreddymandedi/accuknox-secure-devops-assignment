# Security model & design decisions

## Threats addressed
- Compromised container escaping to the node → non-root user, dropped
  capabilities, read-only root filesystem, seccomp RuntimeDefault,
  `allowPrivilegeEscalation: false`.
- Lateral movement inside the cluster → default-deny NetworkPolicy; the app
  can receive traffic only from the ingress namespace and can call out only
  to DNS.
- Over-privileged workload identity → dedicated ServiceAccount with a Role
  that can `get` exactly one ConfigMap; token automount disabled.
- Vulnerable or malicious image reaching production → multi-stage minimal
  image, Trivy gate in CI failing on CRITICAL findings, secret scan before
  build.
- Cloud credential theft → IAM role scoped to one S3 prefix, IMDSv2 required,
  encrypted EBS, SSH restricted to an admin /32, S3 public access blocked.

## Where runtime enforcement (KubeArmor / eBPF) fits
The controls above are preventive at deploy time. Runtime enforcement adds
the missing layer: even if an attacker exploits the app, a kernel-level
policy (LSM/eBPF, as KubeArmor implements) blocks unexpected process
execution, file access and network connections inline. That is the natural
next step on top of this repository: define an allow-list policy for the
secure-app workload (only `python app.py`, only `/app` reads, only port 8080)
and enforce it in the cluster. I have studied this model; I have not run it
in production yet, and I would say so plainly in an interview.

## Availability decisions
- 3 replicas + PodDisruptionBudget (minAvailable 2) so node drains and
  rolling updates never take the service down.
- RollingUpdate with maxUnavailable 0; readiness probe gates traffic.
- HPA 3→10 replicas at 70% CPU for load spikes.
- Automatic rollback in Jenkins on pipeline failure (`rollout undo`).
