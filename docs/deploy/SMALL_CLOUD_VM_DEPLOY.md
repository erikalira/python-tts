# Small Cloud VM Deploy

Run the Discord bot continuously on a single small cloud instance.

Owner: the repository maintainer. Last reviewed: 2026-11-28 against
`scripts/deploy/release.sh` and `scripts/deploy/deploy-gcp.sh`.

Audience: the maintainer shipping a release (start at
[Release and deploy](#release-and-deploy)) and anyone provisioning a new host
(start at [First-time setup](#first-time-setup)).

Production runs on the **GCP e2-micro** (`us-central1`, amd64). The OCI Ampere
A1 target is provisioned but has no instance yet (`Out of host capacity`), so
every OCI-specific note below applies only once that instance exists. Both
targets share the same released image, compose definition, reverse proxy,
`vm-deploy.sh`, and rollback procedure. You do not need both.

| | **OCI Ampere A1** (preferred, not yet running) | **GCP e2-micro** (production) |
| --- | --- | --- |
| Architecture | arm64 | amd64 |
| CPU | 1 OCPU dedicated | 2 vCPU shared, ~0.25 baseline |
| Memory | 6 GB | **1 GB** |
| Disk | 50 GB | 30 GB standard |
| Regions | any with capacity | us-west1, us-central1, us-east1 only |
| Billing risk | Always Free, no card charge | **requires active billing account** |
| Public IPv4 | included free | **billed** (ephemeral by default; static costs more) |
| Availability | frequently out of capacity | reliably available |

OCI is preferred on paper: six times the memory and a dedicated core matter for
`ffmpeg` transcoding and Opus encoding. On GCP, cloud-init provisions 2 GB of
swap and the compose file caps container memory so the kernel restarts the
container rather than killing `dockerd` or `sshd`. A later `tofu apply` in
`infra/environments/oci` creates only the missing instance; the network
resources cost nothing while waiting.

GCP costs OCI does not have: the Free Tier requires an active billing account
and bills automatically past its limits, and it includes only 1 GB/month of
egress outside North America. A voice bot produces continuous egress, so check
your traffic against the current published limits.

The Windows, Docker/Postgres, and Render targets remain supported; see
[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md). The decision behind these targets is
[ADR 0008](../adr/0008-oci-ampere-a1-deployment-target.md); the move to
IAP-only access is [ADR 0009](../adr/0009-iap-only-ssh-and-local-deploys.md);
approved deploys from GitHub Actions are
[ADR 0010](../adr/0010-approved-ci-deploys-through-iap.md).

## Release and deploy

There are two ways to release and deploy, and both end in the same
`vm-deploy.sh` on the host:

- **From your machine**, with `release.sh` and `deploy-gcp.sh` (below).
- **From GitHub, including the mobile app**, with the `Cut Release` and
  `Deploy Cloud VM` workflows, after a one-time setup (see
  [Deploy from GitHub](#deploy-from-github)).

Nothing deploys on push, and nothing reaches production without your action or
approval.

Prerequisites on the local machine: `gcloud` authenticated (`gcloud auth login`)
with a project selected (`gcloud config set project <project-id>`, or
`GCP_PROJECT`), `gh` authenticated (`gh auth login`), and an IAM role that allows
IAP tunneling (see [Access](#access)).

### Release a new version

Bump `src/__version__.py` and merge to `main` first. The tag must be
`v` + that version.

```bash
./scripts/deploy/release.sh v1.2.3
# asks for confirmation; add --yes to skip
```

`release.sh` checks that you are on a clean `main` level with `origin/main`,
that **CI is green on that commit**, that the tag is new locally and on
`origin`, that it matches `__version__`, and that `gh`, `gcloud`, the SSH key
(see [Access](#access)) and the deploy target are ready. The target check runs
`deploy-gcp.sh --check`, which must describe the instance and find it `RUNNING`;
it does not open SSH or prove that IAP tunneling works. CI is green when every
workflow run triggered by the push of that commit
(`gh run list --commit <sha> --event push`) is `completed` with `success`,
`skipped` or `neutral`, and there is at least one. It does not wait: if a run is
still going it stops with the run's link, so retry once it finishes; a failed
run must be fixed on `main` first. Workflows filtered by `paths` that did not
trigger are simply absent. The one exception is
`Deploy Discord Bot to Windows Server`: it is a deploy on a self-hosted runner,
not a gate, so its run is ignored (everything else stays fail-closed). Runs
register asynchronously, so wait about a minute after the merge before running
`release.sh`. It needs a recent `gh` (`gh run list --commit/--event`). With
`ssh-agent` holding the key you are asked for the passphrase once instead of
several times per deploy.

Once the checks pass, `release.sh` pushes the tag and runs
`deploy-gcp.sh --wait`: wait for the `Release` workflow, deploy over IAP, print
`/health`.

`./scripts/deploy/deploy-gcp.sh --check` can be run on its own. It does not open
SSH, so it does not prove that IAP tunneling works.

Break-glass when the CI gate blocks a release you accept (there is no code
bypass): first try `gh run rerun <run-id>` for a flaky run; otherwise tag and
push by hand, then deploy:

```bash
git tag vX.Y.Z <sha> && git push origin refs/tags/vX.Y.Z
./scripts/deploy/deploy-gcp.sh --wait vX.Y.Z
```

This skips every `release.sh` pre-flight check, so check them yourself:
`<sha>` must be a commit on `origin/main` whose `__version__` equals `X.Y.Z`.

### Roll back

```bash
./scripts/deploy/deploy-gcp.sh --rollback
```

Redeploys the version recorded as `PREVIOUS_APP_VERSION` on the host. It never
rebuilds an image, and the previous image is kept (only dangling layers are
pruned), so nothing is re-downloaded. To go to any known-good tag, redeploy it:

### Redeploy an existing tag

```bash
./scripts/deploy/deploy-gcp.sh v1.2.3
./scripts/deploy/deploy-gcp.sh --wait v1.2.3   # wait for its Release run first
```

### Tag form

Always pass the git tag form, `v1.2.3`. The release workflow publishes with
`type=semver,pattern={{version}}`, which strips the `v`, so the image in GHCR is
`1.2.3`. The scripts accept `v1.2.3` and resolve it; `APP_VERSION` in the
runtime file records the registry form.

### What `vm-deploy.sh` does on the host

1. validates the tag is semantic, rejecting `latest`
2. confirms the image exists with a manifest entry for the host's architecture
3. pulls the image
4. records the current version as `PREVIOUS_APP_VERSION`
5. restarts the container on the new tag
6. waits for `/health`, then `/ready`
7. fails with container logs if either check does not pass
8. prunes dangling layers only, keeping tagged images for fast rollback

Run it by hand through an IAP shell if you ever need to
(`/opt/python-tts/scripts/vm-deploy.sh v1.2.3`, or `--rollback`).

### Exit codes of `deploy-gcp.sh`

| Code | Meaning |
| --- | --- |
| 0 | Deployed, `/health` answered (`--check`: instance is `RUNNING`) |
| 1 | Usage or validation failure (bad tag, missing `gcloud`/`gh`) |
| 2 | `vm-deploy.sh` failed or `/health` is not answering: run `--rollback` |
| 3 | SSH through IAP failed: see [Access troubleshooting](#access) |

`release.sh` exits 1 for any pre-flight failure; once the tag is pushed,
`deploy-gcp.sh`'s codes apply. If the deploy fails after the tag was pushed, the
tag stays published: fix forward, or roll back and cut a new tag.

Overrides for `deploy-gcp.sh`: `GCP_INSTANCE` (`python-tts-bot`), `GCP_ZONE`
(`us-central1-a`), `GCP_PROJECT`, `DEPLOY_USER` (`ubuntu`), `APP_DIR`
(`/opt/python-tts`), `RELEASE_WORKFLOW` (`release.yml`), `GCP_SSH_KEY_FILE`
(`~/.ssh/python-tts-gcp`), `GCP_STRICT_HOST_KEY_CHECKING` (`yes`; only `yes` or
`ask` are accepted, host key checking is never disabled). `vm-bootstrap-env.sh
--iap` honours the same `GCP_*` variables, and `--ssh-key <path>` overrides
`GCP_SSH_KEY_FILE`. `release.sh` also reads `GCP_SSH_KEY_FILE` for its
pre-flight.

### Verify

```bash
./scripts/deploy/deploy-gcp.sh --help   # confirms the script runs; deploys nothing
gcloud compute instances describe python-tts-bot --zone us-central1-a --format='value(status)'   # RUNNING
```

A deploy is confirmed when `deploy-gcp.sh` prints `Health: {"status": "healthy"}`
and the bot appears online in your Discord server and answers a command.

## Access

This is the canonical description of how to reach the production host. Other
documents link here.

SSH goes through **Identity-Aware Proxy (IAP)**. The firewall rule
`python-tts-allow-ssh` admits only Google's IAP range, `35.235.240.0/20`, on
port 22, so a direct `ssh ubuntu@<ip>` times out from anywhere. The instance's
public IP, ephemeral or not, and your own IP do not matter for deploys.

The scripts authenticate with **your own key**, the one whose public half is
`ssh_public_key` in OpenTofu (default `~/.ssh/python-tts-gcp`, override with
`GCP_SSH_KEY_FILE`).

> **Keep `ssh_public_key` equal to the `.pub` of `GCP_SSH_KEY_FILE`.** The
> instance accepts only the OpenTofu key (`block-project-ssh-keys`), and every
> `tofu apply` rewrites `ssh-keys` to it. A key `gcloud` added on its own (a
> plan line removing `ubuntu:ssh-ed25519 ... <you>@<host>`) is dropped by the
> next apply, and with it your SSH access. Check with
> `cat ~/.ssh/python-tts-gcp.pub` before applying.

They pass it as `--ssh-key-file` and refuse to run if the
private key or its `.pub` is missing: otherwise `gcloud` would generate a
passphrase-less `~/.ssh/google_compute_engine` and push it into metadata. A key
without a passphrase works but prints a warning; protect it with
`ssh-keygen -p -f ~/.ssh/python-tts-gcp`. The passphrase is asked on your
terminal (even during uploads), or served by `ssh-agent` (`ssh-add
~/.ssh/python-tts-gcp`).

Open a shell on the host:

```bash
gcloud compute ssh ubuntu@python-tts-bot --zone us-central1-a --tunnel-through-iap \
  --ssh-key-file ~/.ssh/python-tts-gcp --strict-host-key-checking=yes
```

Run one command without a shell:

```bash
gcloud compute ssh ubuntu@python-tts-bot --zone us-central1-a --tunnel-through-iap \
  --ssh-key-file ~/.ssh/python-tts-gcp --strict-host-key-checking=yes \
  --command 'curl -s http://127.0.0.1:10000/health'
```

The instance sets `enable-guest-attributes = "TRUE"` in its metadata, so the
guest agent publishes the SSH host keys and `gcloud` pins them in
`~/.ssh/google_compute_known_hosts` from the first connection, with
`--strict-host-key-checking=yes` (the scripts' default). Without guest
attributes the first connection would be trusted blindly. Recreating the
instance gives it a new ID and a new key; that is expected.

Verify the instance publishes its host keys:

```bash
gcloud compute instances get-guest-attributes python-tts-bot --zone us-central1-a --query-path=hostkeys/
```

The metadata change is applied in place by `tofu apply` (no recreation), but the
guest agent on an **existing** instance may not publish the keys right away.
Verify, then escalate, one step at a time, re-running the command above after
each:

1. `sudo systemctl restart google-guest-agent`, run over IAP from a shell
   (`--strict-host-key-checking=ask` if `yes` cannot connect yet; see below).
2. Only if the listing is still empty, a clean `sudo reboot` in a quiet window.
3. `gcloud compute instances reset python-tts-bot --zone us-central1-a` only for
   a hung host: it is a hard reset.

Until the command lists keys, `yes` can fail on a new connection.
`GCP_STRICT_HOST_KEY_CHECKING=ask` prompts instead (never `no`), but compare the
fingerprint it offers with the `get-guest-attributes` output (or the serial
console) before accepting; otherwise it is blind trust again.

The instance also sets `block-project-ssh-keys = "TRUE"`: project-level SSH keys
no longer reach it, and the `ssh-keys` entry managed by OpenTofu is the only
accepted key. The user (`DEPLOY_USER`, `ssh_username`) and the key must match
OpenTofu; on a mismatch `gcloud` pushes a key to the instance metadata, which the
next `tofu apply` reverts.

### Rolling out host-key pinning (one time)

Do these in order, once, on the existing instance:

1. The key and its `.pub` exist at `GCP_SSH_KEY_FILE` (default
   `~/.ssh/python-tts-gcp`), the key has a passphrase, and it is loaded in
   `ssh-agent` (`ssh-add ~/.ssh/python-tts-gcp`).
2. `ssh_public_key` in `terraform.tfvars` equals that `.pub`, and `ssh_username`
   equals `DEPLOY_USER`.
3. `tofu plan` in `infra/environments/gcp` shows only an in-place metadata update
   (`enable-guest-attributes`, `block-project-ssh-keys`). **Stop** on "must be
   replaced" or any change to `ssh-keys`.
4. The maintainer runs `tofu apply`.
5. Verify guest attributes with `get-guest-attributes ... --query-path=hostkeys/`,
   escalating as described above.
6. Test connectivity: `gcloud compute ssh ubuntu@python-tts-bot --zone
   us-central1-a --tunnel-through-iap --ssh-key-file ~/.ssh/python-tts-gcp
   --strict-host-key-checking=yes --command true`. Do not rehearse `--rollback`
   against production. `grep -c '^compute\.' ~/.ssh/google_compute_known_hosts`
   should now count the pinned instance.
7. Run the first real `release.sh`. Afterwards `gcloud compute instances
   describe python-tts-bot --zone us-central1-a` must show `ssh-keys` unchanged,
   and no "Updating ... ssh metadata" line should have appeared.

Emergency rollback when the key is not at the default path:
`GCP_SSH_KEY_FILE=<path> ./scripts/deploy/deploy-gcp.sh --rollback`.

Why the allowlist holds `35.235.240.0/20` and not a personal address: home IPs
change, and GitHub-hosted runner ranges are too large and volatile to allowlist.
IAP authenticates by Google identity instead of source address.

Troubleshooting (exit code 3 or a hanging connection):

| Symptom | Fix |
| --- | --- |
| `gcloud` asks to log in, or `Reauthentication required` | `gcloud auth login` |
| `Error 4033` / `not authorized` on the tunnel | Grant your account the IAP tunnel role (`roles/iap.tunnelResourceAccessor`) on the project |
| Connection times out | Confirm the rule still allows the IAP range: `gcloud compute firewall-rules describe python-tts-allow-ssh --format='value(sourceRanges)'` shows `35.235.240.0/20`; if not, fix `ssh_allowed_cidrs` in the maintainer's `terraform.tfvars` and re-run `tofu apply` |
| `Instance ... is TERMINATED` | `gcloud compute instances start python-tts-bot --zone us-central1-a` |

On Windows, run `gcloud` from PowerShell, or from WSL if it is installed there.

## Operate

Commands below run on the host; open a shell as shown in [Access](#access).

### Logs

```bash
cd /opt/python-tts
docker compose --env-file .env.runtime -f compose.yaml logs -f bot
docker compose --env-file .env.runtime -f compose.yaml logs --tail 100 bot
docker compose --env-file .env.runtime -f compose.yaml ps
docker compose --env-file .env.runtime -f compose.yaml --profile https logs caddy   # when HTTPS is on
```

Log rotation is set in two places so an always-on bot cannot fill the disk: the
Docker daemon caps every container at 3 files of 10 MB, and the compose services
set the same limits.

### Updating the Caddyfile

A release does **not** ship `deploy/vm/Caddyfile`. Only
`scripts/deploy/vm-bootstrap-env.sh` installs it (and it also overwrites
`.env.runtime`), and `deploy-gcp.sh` does not recreate Caddy when only that file
changed. Caddy runs with `admin off`, so it cannot reload: recreate the
container. HTTPS is unavailable for a few seconds; the bot keeps running.

Check the change locally first, from the repository root, at the commit you will
ship. No upstream listens, so the request gets a `502`, which Caddy writes to
both loggers:

```bash
docker run --rm -d --name caddy-check -p 127.0.0.1:18080:18080 \
  -e PUBLIC_HOSTNAME=http://localhost:18080 -e BOT_HTTP_PORT=1 \
  -e ACME_EMAIL=ops@example.com \
  -v "$PWD/deploy/vm/Caddyfile:/etc/caddy/Caddyfile:ro" caddy:2.10-alpine
sleep 2
curl -s -o /dev/null -w '%{http_code}\n' -H 'X-Bot-Token: redaction-check-dummy' http://localhost:18080/speak   # 502
docker logs caddy-check 2>&1 | grep -c '"status":502'              # at least 1
docker logs caddy-check 2>&1 | grep -c 'redaction-check-dummy'     # 0
docker exec caddy-check grep -c '"status":502' /data/access.log    # at least 1
docker exec caddy-check grep -c 'redaction-check-dummy' /data/access.log   # 0
docker stop caddy-check
```

Then copy the file over IAP:

```bash
gcloud compute scp --zone us-central1-a --tunnel-through-iap \
  --ssh-key-file ~/.ssh/python-tts-gcp --strict-host-key-checking=yes \
  deploy/vm/Caddyfile ubuntu@python-tts-bot:/tmp/Caddyfile.new
```

On the host (see [Access](#access)), validate it, install it and recreate Caddy.
Do not continue if validation fails.

```bash
cd /opt/python-tts
grep -c '^ACME_EMAIL=.' .env.runtime   # 1; the Caddyfile does not parse with it empty
docker run --rm -e PUBLIC_HOSTNAME=tts.example.com -e ACME_EMAIL=ops@example.com \
  -v /tmp/Caddyfile.new:/etc/caddy/Caddyfile:ro caddy:2.10-alpine \
  caddy validate --config /etc/caddy/Caddyfile
cp caddy/Caddyfile caddy/Caddyfile.previous
install -m 0644 /tmp/Caddyfile.new caddy/Caddyfile
docker compose --env-file .env.runtime -f compose.yaml --profile https up -d --force-recreate --no-deps caddy
docker compose --env-file .env.runtime -f compose.yaml --profile https ps caddy   # Up, not restarting
curl -s -o /dev/null -w '%{http_code}\n' https://tts.example.com/health           # 200
curl -s -o /dev/null -w '%{http_code}\n' 'https://tts.example.com/voices?query=a'  # 401; 404 = old Caddyfile or old bot
```

Rolling the bot image back to 1.5.0 leaves `/voice-context` unauthenticated on
the public proxy.

To revert, `install -m 0644 caddy/Caddyfile.previous caddy/Caddyfile` and run the
same `up -d --force-recreate` command. An image rollback does not touch this file.

### Removing a logged `X-Bot-Token` (one time)

Caddyfiles from before this fix wrote the token in plain text to
`/data/access.log` (`/opt/python-tts/caddy/data/` on the host) and, on proxy
errors, to the Caddy container log. Treat the token as exposed. The maintainer
does these steps **in this order**: a token rotated before the fix is live is
logged again.

1. Update the Caddyfile as above. Recreating the container also discards the old
   container log. Do not revert to `Caddyfile.previous` afterwards.
2. Delete the old access logs, rolled and compressed ones included. Caddy is
   stopped so it does not keep writing to a deleted file. This erases the access
   history; review it first if you need it, without printing header fields.

   ```bash
   cd /opt/python-tts
   docker compose --env-file .env.runtime -f compose.yaml --profile https stop caddy
   sudo rm -f caddy/data/access.log caddy/data/access-*.log*
   docker compose --env-file .env.runtime -f compose.yaml --profile https up -d --no-deps caddy
   ```

3. Send a dummy token, then count. Never print matching lines.

   ```bash
   curl -s -o /dev/null -w '%{http_code}\n' -X POST -H 'X-Bot-Token: redaction-check-dummy' https://tts.example.com/speak   # 401
   sudo grep -c '"uri":"/speak"' caddy/data/access.log          # at least 1: the request was logged
   sudo grep -c '"X-Bot-Token":' caddy/data/access.log          # 0
   sudo grep -c 'redaction-check-dummy' caddy/data/access.log   # 0
   docker logs tts-caddy 2>&1 | grep -c '"X-Bot-Token":'        # 0
   ```

   Stop here if any "0" is not `0`.
4. Rotate the token: generate one with `openssl rand -hex 32`, set
   `BOT_SPEAK_TOKEN` in `/opt/python-tts/.env.runtime` with an editor (keep mode
   `0600`), and recreate the bot:

   ```bash
   docker compose --env-file .env.runtime -f compose.yaml up -d --force-recreate --no-deps bot
   curl -s http://127.0.0.1:10000/ready   # ready, once the bot has started
   ```

5. Set the same token in the Desktop App, and in your password manager or any
   copy of `.env.vm` (a later bootstrap would otherwise restore the old one).
   Confirm that the Desktop App can speak.

### Health

```bash
curl http://127.0.0.1:10000/health   # {"status": "healthy"}
curl http://127.0.0.1:10000/ready    # {"status": "ready", "dependencies": [...]}
```

`/ready` returns `503` until dependencies are satisfied, which is what the
deploy script waits on. With HTTPS enabled, `curl https://tts.example.com/health`
works from anywhere.

### Reboot recovery

The bot returns after a reboot, a Docker restart, or a crash: the container uses
`restart: unless-stopped`, cloud-init enables Docker at boot, and the daemon
runs with `live-restore`. Verify deliberately:

```bash
sudo reboot
# reconnect after about a minute, then:
docker ps --format '{{.Names}}\t{{.Status}}'   # the bot container is Up
curl -s http://127.0.0.1:10000/health
systemctl is-enabled docker                    # enabled
```

### Live-stream notifications (optional)

The `/streams` commands announce registered Twitch streamers in a Discord
channel. The feature is off until the bot has Twitch application credentials;
without them the bot starts normally and `/streams` replies that the feature is
not configured.

1. Create an application at <https://dev.twitch.tv/console/apps> and copy its
   Client ID and a Client Secret (client-credentials grant, not a user login).
2. Add `TWITCH_CLIENT_ID` and `TWITCH_CLIENT_SECRET` to `/opt/python-tts/.env.runtime`
   (keep mode `0600`; see [Runtime env file](#runtime-env-file)). Set both or
   neither: a lone value disables the feature and logs a configuration error.
3. Apply it. Editing `.env.runtime` does not change a running container; redeploy
   a tag, or recreate the service in place:

   ```bash
   cd /opt/python-tts
   docker compose --env-file .env.runtime -f compose.yaml up -d --force-recreate bot
   ls -ld /opt/python-tts/configs   # must be owned by 1000:1000; the bot creates stream_notifications/ inside it
   ```

4. In Discord, an admin with Manage Server runs `/streams set-channel`, then
   `/streams add streamer:<name>`.

State is JSON under `configs/stream_notifications/<guild_id>.json` on the
existing bind mount, so there is no schema step. A rollback leaves announcements
already posted in their channels; delete them by hand.

### Disaster recovery

This host holds very little state.

| What | Where | Backup |
| --- | --- | --- |
| Runtime secrets | `/opt/python-tts/.env.runtime` | Password manager or secret store. **Never** a public backup |
| Bot configuration | `/opt/python-tts/configs/` | Regular copy; the only stateful data |
| Deployed version | `APP_VERSION` in `.env.runtime` | Also in the GitHub release history |
| Certificates | `/opt/python-tts/caddy/data` | Not required; Caddy re-issues them |

Back up the configuration directory from your machine:

```bash
gcloud compute ssh ubuntu@python-tts-bot --zone us-central1-a --tunnel-through-iap \
  --ssh-key-file ~/.ssh/python-tts-gcp --strict-host-key-checking=yes \
  --command 'sudo tar czf - -C /opt/python-tts configs' > tts-configs-backup.tar.gz
```

Recover on a new instance: provision it (`tofu apply`), redo
[First-time setup](#first-time-setup) steps 3 to 4, restore `configs/`, then
deploy a tag.

```bash
gcloud compute scp --zone us-central1-a --tunnel-through-iap \
  --ssh-key-file ~/.ssh/python-tts-gcp --strict-host-key-checking=yes \
  tts-configs-backup.tar.gz ubuntu@python-tts-bot:/tmp/
gcloud compute ssh ubuntu@python-tts-bot --zone us-central1-a --tunnel-through-iap \
  --ssh-key-file ~/.ssh/python-tts-gcp --strict-host-key-checking=yes \
  --command 'sudo tar xzf /tmp/tts-configs-backup.tar.gz -C /opt/python-tts && sudo chown -R 1000:1000 /opt/python-tts/configs'
./scripts/deploy/deploy-gcp.sh v1.2.3
```

There is no database to restore on this target. For durable Postgres use
[DOCKER_POSTGRES_DEPLOY.md](DOCKER_POSTGRES_DEPLOY.md) and
[BACKUP_AND_RESTORE_DATABASE.md](BACKUP_AND_RESTORE_DATABASE.md).

## First-time setup

Done once per host. Routine releases never repeat it.

### 1. Prerequisites

| Requirement | Notes |
| --- | --- |
| OpenTofu | `>= 1.6.0` |
| SSH key pair | Public key goes to OpenTofu; the private key never does. GCP scripts expect `~/.ssh/python-tts-gcp`: `ssh-keygen -t ed25519 -f ~/.ssh/python-tts-gcp` and **set a passphrase** (or point `GCP_SSH_KEY_FILE` at an existing key) |
| Discord bot token | From the Discord Developer Portal |
| `BOT_SPEAK_TOKEN` | Generate with `openssl rand -hex 32` |
| Domain name | Optional. Required only for public HTTPS `/speak` |
| **GCP:** project | Compute Engine API enabled, and an **active billing account** (required even for Free Tier) |
| **GCP:** credentials | `gcloud auth application-default login`, or `GOOGLE_APPLICATION_CREDENTIALS` pointing at a service account key |
| **OCI:** account and API credentials | A compartment you can create resources in; `oci setup config`, upload the public key under Profile → User Settings → API Keys; verify with `oci iam region-subscription list` |

### 2. Provision with OpenTofu

GCP (production):

```bash
cd infra/environments/gcp
cp terraform.tfvars.example terraform.tfvars   # edit: project ID, zone, SSH public key (~/.ssh/python-tts-gcp.pub), ssh_allowed_cidrs
gcloud auth application-default login
tofu init
tofu fmt -check
tofu validate
tofu plan
tofu apply
tofu output instance_public_ip
```

OCI (retry until capacity appears; `make oci-retry` always runs `tofu init` first):

```bash
cd infra/environments/oci
cp terraform.tfvars.example terraform.tfvars   # edit: OCIDs, region, availability domain, SSH public key, admin CIDR
tofu init
tofu fmt -check
tofu validate
tofu plan
tofu apply
tofu output instance_public_ip
```

`terraform.tfvars` is gitignored. Never commit it. `.terraform/` holds
downloaded providers, not state; it is safe to delete, and if a command reports
"Module not installed", re-run `tofu init`.

For GCP, set `ssh_allowed_cidrs = ["35.235.240.0/20"]` so the firewall admits
the IAP range (see [Access](#access)). The variable is required and
`0.0.0.0/0` is rejected. The OCI network security group has no IAP equivalent:
`ssh_allowed_cidrs` there must be your own administrative range.

On GCP the instance also enables guest attributes so `gcloud` can pin the host
key from the first connection. After `tofu apply`, check
`gcloud compute instances get-guest-attributes python-tts-bot --zone us-central1-a --query-path=hostkeys/`;
on an instance that already existed, reboot it if that lists nothing (see
[Access](#access)).

#### Variables

| Variable | OCI default | GCP default | Notes |
| --- | --- | --- | --- |
| `tenancy_ocid`, `compartment_ocid`, `availability_domain` | required | n/a | e.g. `Uocm:SA-SAOPAULO-1-AD-1` |
| `project_id` | n/a | required | |
| `region` | required (e.g. `sa-saopaulo-1`) | `us-central1` | GCP accepts only the three Free Tier regions |
| `zone` | n/a | `us-central1-a` | Must be inside `region` |
| `ssh_public_key` | required | required | Public key material only |
| `ssh_allowed_cidrs` | required | required | `0.0.0.0/0` is rejected |
| `machine_type` | n/a | `e2-micro` | Anything else is billed |
| `instance_ocpus` / `instance_memory_gb` | `1` / `6` | n/a | Max 4 / 24 |
| `boot_volume_size_gb` (OCI) / `boot_disk_size_gb` (GCP) | `50` (max 200) | `30` | GCP: Free Tier allowance |
| `boot_disk_type` | n/a | `pd-standard` | Only this type is covered |
| `instance_image_ocid` | `""` | n/a | Empty discovers the newest Ubuntu 24.04 ARM64 image |
| `enable_public_https` | `false` | `false` | Opens 80 and 443 |
| `public_hostname` | `""` | `""` | Required when HTTPS is enabled |
| `bot_http_allowed_cidrs` | `[]` | `[]` | Opt-in direct access; `0.0.0.0/0` is rejected |
| `use_static_ip` | n/a | `false` | Reserve a billed static IP. Enable only with DNS |

The OCI image is resolved through the `oci_core_images` data source. If `tofu
plan` finds no match, set `instance_image_ocid` from the OCI console (**Compute →
Instances → Create → Change image**). On both targets an image update alone does
not recreate a running instance; recreate it deliberately to move to a newer
image.

### 3. Runtime env file

Cloud-init installs Docker and prepares `/opt/python-tts`. Create the runtime
configuration locally from the example:

```bash
cp .env.vm.example .env.vm   # fill DISCORD_TOKEN, BOT_SPEAK_TOKEN, BOT_IMAGE; PUBLIC_HOSTNAME only for HTTPS
./scripts/deploy/vm-bootstrap-env.sh --iap --env-file ./.env.vm   # GCP (IAP-only SSH)
# OCI variant, direct SSH from an allowlisted address:
# ./scripts/deploy/vm-bootstrap-env.sh --host <PUBLIC_IP> --env-file ./.env.vm
```

`--app-dir` (default `/opt/python-tts`) accepts only `/opt/<name>`,
`/srv/<name>` or `/home/<--user>/<name>`, where `<name>` is a single component
of letters, digits, `.`, `_` or `-` that does not start with `.` or `-`.

The script installs `.env.vm` as `/opt/python-tts/.env.runtime` with mode `0600`
and copies the compose file, Caddyfile, and deploy script. It refuses to run if
`DISCORD_TOKEN` or `BOT_SPEAK_TOKEN` is empty or a placeholder. `.env.vm` holds
real secrets: store it in a password manager and delete the local copy.

Editing the file later is a one-time step per new variable (for example the
Twitch credentials above), not part of each release. It never leaves the host
except in the backup described under [Disaster recovery](#disaster-recovery).

### 4. First deploy

```bash
./scripts/deploy/deploy-gcp.sh v1.2.3
```

On OCI, open a shell through its own SSH command (`tofu output ssh_command`) and
run `/opt/python-tts/scripts/vm-deploy.sh v1.2.3`.

### Free-tier notes

Read before applying.

**OCI.** Always Free is a property of your tenancy, not this repository, and
Oracle's limits can change. Ampere A1 capacity is tenancy-wide. Verify your
allocation in the console before `tofu apply`. This configuration defaults to
1 OCPU, 6 GB, 50 GB boot volume (rejecting more than 4 OCPUs, 24 GB, 200 GB) and
provisions no load balancer, database, or managed service. These are guardrails
against an accidentally large instance, not a guarantee against charges.

**GCP.** The Free Tier covers **one** e2-micro in `us-west1`, `us-central1`, or
`us-east1` with 30 GB of standard disk, per billing account, and charges
automatically past a limit. This configuration rejects other regions, defaults
to `e2-micro` (warning on another shape), caps the boot disk at 30 GB, and
provisions no load balancer, Cloud NAT, or database. Not covered by the
allowance:

- **The public IPv4 address.** GCP bills every public IPv4, including one on a
  Free Tier instance. The default is ephemeral because a reserved static address
  bills higher and keeps billing while reserved, even when the instance is
  stopped. Set `use_static_ip = true` only once a DNS record depends on a stable
  address.
- **Egress**: 1 GB/month outside North America.

Check current rates before relying on any figure here, and set a budget alert
under Billing → Budgets & alerts (it notifies; it does not cap spending).
Stopping the instance does not stop all charges; `tofu destroy` does.

### Memory on e2-micro

1 GB is the real constraint. cloud-init provisions a 2 GB swap file with
`vm.swappiness=10` as an OOM cushion, and `docker-compose.vm.yml` sets
`mem_limit` (default `768m`) so the kernel restarts the bot container instead of
picking `dockerd` or `sshd`. On the roomier OCI host, set `BOT_MEMORY_LIMIT=2g`
in the runtime file. If the bot is repeatedly OOM-killed under real load, move
to OCI or accept a billed `e2-small`.

### DNS and HTTPS

Public `/speak` access is off by default.

1. Set `enable_public_https = true` and `public_hostname = "tts.example.com"`,
   then `tofu apply`. This opens `80/tcp` (ACME HTTP-01 and the HTTPS redirect
   only) and `443/tcp`.
2. Create one DNS record: `tts.example.com. A <PUBLIC_IP>`. On GCP the address
   is ephemeral by default, so the record breaks if the instance is recreated
   unless `use_static_ip = true`.
3. Set `PUBLIC_HOSTNAME` in the runtime env file and redeploy. The deploy script
   starts the `https` profile when `PUBLIC_HOSTNAME` is set.

Caddy requests a Let's Encrypt certificate on first start, renews it, and keeps
it in `/opt/python-tts/caddy/data`. The Desktop App then uses
`DISCORD_BOT_URL=https://tts.example.com`. `BOT_SPEAK_TOKEN` guards `/speak`,
`/voice-context` and `/voices` (`X-Bot-Token` header); Caddy adds transport security, not
authentication. Caddy logs request headers, so the Caddyfile deletes
`X-Bot-Token` from its logs (see
[Updating the Caddyfile](#updating-the-caddyfile)).

Only `/speak`, `/voice-context`, `/voices`, and `/health` are proxied. A host
whose Caddyfile predates `/voices` answers `404` to Desktop App voice search over
HTTPS until the file is updated. `/ready`,
`/observability`, `/version`, and `/about` are reachable from the host only:
they describe runtime internals and have no authentication.

Without a hostname the bot port is not reachable from the internet. For
administration, tunnel it over IAP and query locally:

```bash
gcloud compute ssh ubuntu@python-tts-bot --zone us-central1-a --tunnel-through-iap \
  --ssh-key-file ~/.ssh/python-tts-gcp --strict-host-key-checking=yes \
  -- -L 10000:127.0.0.1:10000
# then, in another terminal:
curl http://127.0.0.1:10000/health
```

A CIDR allowlist for direct access exists as an explicit opt-in
(`bot_http_allowed_cidrs`), but it carries plain HTTP and is not recommended.

## Architecture

```mermaid
flowchart TD
    dev[Maintainer] -->|release.sh: git push tag vX.Y.Z| gh[GitHub]
    gh --> actions[GitHub Actions Release]
    actions -->|buildx amd64 + arm64| ghcr[("GHCR multi-arch manifest<br/>signed, SBOM, provenance")]

    dev -->|"deploy-gcp.sh<br/>gcloud compute ssh via IAP"| vm
    ghcr -->|docker pull| vm

    subgraph host["Cloud VM (GCP e2-micro amd64, or OCI A1 arm64) — Ubuntu 24.04"]
        subgraph vm["/opt/python-tts"]
            caddy["Caddy :443<br/>automatic TLS (optional)"]
            bot["python-tts container<br/>127.0.0.1:10000"]
            cfg[("configs<br/>bind mount")]
            caddy --> bot
            bot --- cfg
        end
    end

    bot -->|outbound WSS| discord[Discord Gateway and Voice]
    desktop[Desktop App] -->|"HTTPS POST /speak<br/>X-Bot-Token"| caddy

    style ghcr fill:#1f6feb,color:#fff
    style bot fill:#238636,color:#fff
    style cfg fill:#8957e5,color:#fff
```

Not on this host: Postgres, Redis, Grafana, Prometheus, Tempo, Alertmanager, and
the OTel collector. The bot uses JSON config storage and an in-memory queue so it
fits in 1 GB (GCP) or 1 OCPU / 6 GB (OCI).

## Deploy from GitHub

Release and deploy without a computer, from the GitHub mobile app or a browser.
The design and its threat model are [ADR 0010](../adr/0010-approved-ci-deploys-through-iap.md).

### Daily use

1. **Bump the version** in a pull request (`src/__version__.py` and
   `CHANGELOG.md`) and merge it.
2. **Cut the release:** Actions → **Cut Release** → Run workflow on `main`,
   `version` = the new version without `v` (e.g. `1.6.0`). It checks the version
   file, that the tag is new and that the Tests workflow passed on that commit,
   then tags and starts **Release**.
3. **Approve the deploy:** when Release has published the image, its
   *Deploy to production* job waits for you ("Review deployments" → approve).
   GitHub notifies you; approve in the app. Rejecting leaves production as is.
   This step exists only with `CD_DEPLOY_AFTER_RELEASE=true` (set by
   `setup-ci-deploy.sh --enable-cd`); otherwise run step 4 yourself.
4. **Deploy or roll back on demand:** Actions → **Deploy Cloud VM** → Run
   workflow, `release_tag` = `v1.6.0` (or `rollback`), then approve. Use
   `dry_run: true` to only check that the image exists for the host.

### What protects production

| Layer | Control |
|---|---|
| Who can start it | Only accounts with write access can run workflows. |
| Approval | The `cloud-vm-production` environment requires you as reviewer and accepts only `main` and `v*` refs. |
| Google access | No key: Workload Identity Federation accepts only this repository (numeric id) in that environment, for a service account that can only open an IAP tunnel to the bot instance and read it. |
| Network | Unchanged: port 22 admits only Google's IAP range. |
| On the host | The deploy key belongs to `ci-deploy` and is bound to a forced command that accepts `deploy vX.Y.Z`, `rollback` or `health`, logs each request to syslog (`journalctl -t python-tts-ci-deploy`), and refuses everything else. |
| Host identity | The host key comes from guest attributes (through the Compute API) or from `VM_CI_DEPLOY_KNOWN_HOSTS`, read by `setup-ci-deploy.sh` over your own pinned connection; it is checked strictly. |

### One-time setup (on your machine)

1. Confirm `ssh_public_key` in `infra/environments/gcp/terraform.tfvars` is the
   `.pub` of your `GCP_SSH_KEY_FILE` (see [Access](#access)); otherwise the
   apply removes your SSH access and step 2 cannot reach the host. In the same
   file set `ci_deploy_github_repository_id` to the output of
   `gh api repos/erikalira/python-tts --jq .id`, then `tofu apply`. It creates
   the identity pool, the provider, the service account and its two
   instance-scoped roles, and enables the APIs they need.
2. Run `./scripts/deploy/setup-ci-deploy.sh --enable-cd` (drop `--enable-cd` to
   keep deploys on demand). It installs the `ci-deploy` account and forced
   command on the host through IAP, configures the protected environment, stores
   the fresh deploy key as the environment secret `VM_CI_DEPLOY_SSH_KEY` and the
   non-secret identifiers as environment variables, pins the host's SSH public
   keys in `VM_CI_DEPLOY_KNOWN_HOSTS`, and deletes the local key.
3. Check it: Actions → Deploy Cloud VM → `release_tag` = the current version,
   `dry_run: true`, then once without dry run.

What ends up in GitHub, all in the `cloud-vm-production` environment unless
noted:

| Name | Kind | Value |
|---|---|---|
| `VM_CI_DEPLOY_SSH_KEY` | secret | Deploy key; only usable through the forced command and an approved job. |
| `GCP_PROJECT`, `GCP_ZONE`, `GCP_INSTANCE` | variables | Where the host is. |
| `GCP_WORKLOAD_IDENTITY_PROVIDER`, `GCP_DEPLOY_SERVICE_ACCOUNT` | variables | Identity names from `tofu output ci_deploy_settings`; not credentials. |
| `VM_CI_DEPLOY_USER` | variable | `ci-deploy`. |
| `VM_CI_DEPLOY_KNOWN_HOSTS` | variable | The host's SSH public keys (`<type> <base64>` per line), read as root over your admin connection, which is itself pinned. Used with the guest-attribute keys, which an instance that enabled guest attributes after its first boot may never publish. Refresh with `setup-ci-deploy.sh --pin-host-key` after recreating the instance. |
| `CD_DEPLOY_AFTER_RELEASE` | repository variable | `true` to offer the deploy after every release. |
| `VM_TARGET_ARCH` | optional variable | `amd64` (default) for this host. |

Rotate the key by running the script again. Remove CI access with
`--revoke`, and the Google identity by clearing
`ci_deploy_github_repository_id` and applying.

### Other workflows

The `Rollback Bot Image` workflow expects to run **on** the target host, so it
needs a self-hosted runner there and is not the documented path; use
`Deploy Cloud VM` with `rollback`, or `deploy-gcp.sh --rollback`.

## Destroy

```bash
cd infra/environments/gcp   # or infra/environments/oci
tofu destroy
```

Run it from the environment directory: from the repository root there is no
state, so OpenTofu reports "No changes" and destroys nothing. It permanently
deletes the instance and its **boot volume** (including `/opt/python-tts/configs`
and `.env.runtime`), the network (VPC, subnet, and firewall rules on GCP; VCN,
subnet, gateway, route table, and security group on OCI), and the public IP
(a new instance gets a new address; a reserved static address on GCP is released
only by `destroy`). Back up `configs/` and confirm you still hold
`DISCORD_TOKEN` and `BOT_SPEAK_TOKEN` first. Published GHCR images are not
affected.

## Related documents

- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md): choose a deployment shape
- [ENVIRONMENTS.md](ENVIRONMENTS.md): environment variable reference
- [STAGING_AND_ROLLBACK.md](STAGING_AND_ROLLBACK.md): release promotion and rollback concepts
- [ADR 0008](../adr/0008-oci-ampere-a1-deployment-target.md): why this target exists
- [ADR 0009](../adr/0009-iap-only-ssh-and-local-deploys.md): why access is IAP-only and deploys are local
- [../security/THREAT_MODEL.md](../security/THREAT_MODEL.md): runtime threat model
