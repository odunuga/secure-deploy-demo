# Secure deploy demo

A small Python API, with everything needed to test, scan and deploy it to a Linux server over HTTPS.

The API is deliberately simple (a subnet calculator). The focus is on the delivery pipeline and the infrastructure around it.

> **Status:** runs locally. Not yet deployed to a live server.

## How it fits together

```text
Push to main
   └─ GitHub Actions: lint, test, audit, scan → publish image to GHCR
                                                      │
You run Ansible ──────────────────────────────────────┤
                                                      ▼
Internet ── 443 ──► Traefik (HTTPS, rate limit) ──► API container
                    └──────── EC2 server, created by Terraform ───────┘
```

| Part | Tool |
|---|---|
| API | Python, FastAPI |
| Containers | Docker, Docker Compose |
| Reverse proxy and HTTPS | Traefik, Let's Encrypt |
| Cloud infrastructure | Terraform on AWS |
| Server setup and deployment | Ansible |
| CI and image publishing | GitHub Actions |
| Security scanning | Trivy, pip-audit |

## Run it locally

You need Docker running.

```bash
docker compose up --build
```

Then try:

```bash
curl "http://localhost:8080/api/v1/subnet?cidr=10.0.0.7/24"
```

API documentation is at <http://localhost:8080/docs>. Stop everything with `docker compose down`.

## Run the tests

You need Python 3.13.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

## Security decisions

- **No Docker socket in Traefik.** Access to the socket is close to root access on the server, so routes come from files instead.
- **The API cannot reach the internet.** It sits on an internal Docker network, reachable only through Traefik.
- **Locked-down containers.** Both have read-only filesystems, minimal Linux capabilities and no privilege escalation. The API also runs as a non-root user.
- **No `pip` in the final image.** It isn't needed at runtime, and the packages bundled inside it had known vulnerabilities.
- **Only images that pass are published.** Failed tests or a fixable high or critical vulnerability stop the pipeline.
- **Actions are pinned to commit SHAs.** Tags can be moved to point at malicious code.
- **SSH is limited to one IP address**, and password login is turned off.
- **IMDSv2 is required.** Containers can't use the server's AWS metadata service.

## Deploy it

> **This can cost money.** The server, disk and public IP address are billed by AWS. Run `terraform destroy` when you finish.

You need Terraform, Ansible, AWS credentials, an SSH key and a domain name.

1. **Publish the image.** Push to `main` and wait for CI to pass. Then make the package public in its GitHub package settings, so the server can download it.

2. **Create the server.** Copy `terraform.tfvars.example` to `terraform.tfvars` and fill it in. Read the plan before you approve it.

   ```bash
   cd terraform
   terraform init
   terraform apply
   ```

3. **Point your domain** at the `public_ip` output with an A record. Wait until it resolves, or the certificate request will fail.

4. **Deploy.** Copy `inventory.example.ini` to `inventory.ini` and fill it in, using the full commit SHA as the image tag.

   ```bash
   cd ansible
   ansible-playbook playbook.yml
   ```

5. **Confirm the version.** The commit returned should match the one you deployed.

   ```bash
   curl https://your-domain/api/v1/version
   ```

To roll back, set the previous commit SHA in `inventory.ini` and run the playbook again.

## Known limits

- One server, so a restart or server failure causes downtime.
- Deployment is started by hand. Automating it safely would need GitHub OIDC and AWS Systems Manager, so SSH can stay closed to CI.
- Terraform state is stored locally. A team would need a shared, encrypted backend with locking.
- No monitoring or alerting yet.

## Next steps

- [ ] Deploy to a live server
- [ ] Add Prometheus and Grafana
- [ ] Automate deployment with OIDC
- [ ] Add a Kubernetes version using k3s
