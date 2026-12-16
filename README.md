# Secure DevOps Pipeline — AccuKnox Problem Statement

A complete, security-first DevOps implementation: a containerised microservice
deployed to Kubernetes with least-privilege RBAC, NetworkPolicies and hardened
pod security, provisioned on AWS with Terraform, configured with Ansible, and
delivered through a shift-left CI/CD pipeline (Jenkins + GitHub Actions) that
scans code, secrets, IaC and container images before anything ships.

Built by **Mandedi Hareeswar Reddy** — DevOps Engineer (~1 year: Mettkom
Technologies, LG Soft). Skills demonstrated are the ones I use professionally:
AWS (EC2, S3, IAM, VPC), Linux, Docker, Kubernetes, Jenkins, Terraform,
Ansible, Shell scripting and Git.

## Architecture

```
Developer push
     │
     ▼
CI (Jenkins / GitHub Actions)
  ├─ Secret scan (gitleaks-style check)
  ├─ SAST + dependency scan
  ├─ IaC scan (Terraform / k8s manifests)
  ├─ Docker build (multi-stage, non-root, minimal base)
  └─ Image vulnerability scan (Trivy) — fail on CRITICAL
     │
     ▼
Kubernetes (namespace: secure-app)
  ├─ Deployment: 3 replicas, rolling update, probes, resource limits
  ├─ Service + Ingress
  ├─ RBAC: dedicated ServiceAccount, least-privilege Role
  ├─ NetworkPolicy: default-deny + allow only ingress/DNS
  └─ Pod security: non-root, read-only FS, drop ALL capabilities
     │
     ▼
AWS (Terraform): VPC, subnets, security groups, EC2, S3 (encrypted, versioned)
Ansible: host hardening + Docker/Kubernetes node preparation
```

## Repository layout

| Path | What it shows |
|---|---|
| `app/` | Python stdlib HTTP microservice with `/health` and `/ready` endpoints |
| `Dockerfile` | Multi-stage build, non-root user, healthcheck, minimal runtime |
| `k8s/` | Namespace, Deployment, Service, Ingress, ConfigMap, Secret template, RBAC, NetworkPolicy, HPA, PDB |
| `terraform/` | AWS VPC, subnets, security groups, EC2, encrypted S3, least-privilege IAM |
| `ansible/` | Idempotent host-hardening and Docker setup playbooks |
| `Jenkinsfile` | Declarative pipeline: build → scan → test → image scan → deploy |
| `.github/workflows/ci.yml` | Same shift-left gates in GitHub Actions |
| `scripts/` | Health check, log triage and rollback helper scripts |
| `docs/` | Design decisions, security model, SOPs, troubleshooting runbook |

## Quick start (local)

```bash
docker build -t secure-app:local .
docker run -p 8080:8080 secure-app:local
curl localhost:8080/health

kubectl apply -f k8s/
kubectl -n secure-app get pods,svc,ingress
```

## Security principles applied

1. **Least privilege everywhere** — IAM policies, Kubernetes RBAC and
   NetworkPolicies grant only what the workload needs.
2. **Shift-left scanning** — secrets, code, IaC and images are scanned in CI;
   a CRITICAL image finding fails the build.
3. **Hardened runtime** — non-root containers, read-only root filesystem,
   dropped Linux capabilities, seccomp `RuntimeDefault`.
4. **No secrets in git or images** — configuration via ConfigMap, secrets via
   Kubernetes Secrets / CI credentials, never baked into layers.
5. **Defence in depth** — network segmentation, encrypted storage, health
   probes, PodDisruptionBudget and horizontal autoscaling for availability.

## Honest scope note

This repository is a problem-statement implementation. I have professional
experience with the AWS, Docker, Kubernetes, Jenkins, Terraform and Ansible
parts from my roles at Mettkom Technologies and LG Soft. I have not run
KubeArmor/eBPF runtime enforcement in production; `docs/security-model.md`
explains how runtime policy enforcement would be layered on top of the
controls implemented here.
