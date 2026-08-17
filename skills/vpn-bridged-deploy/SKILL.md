---
name: vpn-bridged-deploy
version: 1.0.0
description: "Two-stage Docker build/deploy when the corporate VPN firewall partitions the network: public package registries (PyPI, npm, ghcr.io, proxy.golang.org, packagist.org, crates.io) are reachable off-VPN, but the internal Docker registry / swarm host is reachable only on-VPN. Use when 'uv sync' / 'pip install' / 'bun install' / 'go mod download' / 'composer install' times out during 'docker build', when the user says 'split build and push', when CI is down and they need to deploy from a laptop straddling two networks. The pattern: build with buildx --load off-VPN (image lands in local Docker store, FROM lines resolve from local cache, package fetches go to public registry), reconnect VPN, docker push the locally-built image, run swarm service update. Triggers on 'PyPI timeout', 'package registry blocked', 'off-VPN build', 'two-stage deploy', 'VPN partitions build', 'build-local push-deploy', 'manual_deploy.sh stages'."
author: ffinlo
---

# /vpn-bridged-deploy — bridge a build across two firewall-partitioned networks

## When to use

Only when **both** of these are true at the same time:

1. The destination (internal Docker registry, internal swarm/k8s API) is reachable **only on-VPN**.
2. At least one source the build needs to talk to (PyPI, npm, ghcr.io, proxy.golang.org, packagist.org, crates.io, GitHub for VCS deps) is reachable **only off-VPN** — usually because the corporate firewall blocks it.

Symptoms that should trigger this skill:

- `Failed to fetch ... files.pythonhosted.org ... operation timed out` from `uv sync` or `pip install` inside `docker build`.
- `npm ERR! network ETIMEDOUT` from `npm install` / `bun install` / `pnpm install` inside a build.
- `module lookup disabled` / `connection refused` from `go mod download` inside a build.
- The user has just successfully mirrored base images (so `FROM`/`COPY --from=` works) but `docker build` still fails further down at a per-language package install step.
- The user explicitly says: "the build needs internet but my VPN blocks it", "split build and push", "off-VPN build".

**Don't use this skill when:**

- The user only needs to mirror base images (use `mirror-base-images` instead — that's the upstream half of this problem).
- The user has CI working — let CI do the build, this is a manual-fallback skill.
- The user can configure an internal package mirror (Artifactory / Nexus / devpi / Athens / Verdaccio) that's reachable on-VPN. That's the *systemic* fix; bridging is the workaround. Always ask "does your team have an internal artifact server?" before reaching for this skill — if yes, recommend configuring `UV_INDEX_URL` / `GOPROXY` / `BUN_CONFIG_REGISTRY` / etc. instead.

## The mental model

```
┌──────────── OFF VPN ────────────┐    ┌────────── ON VPN ──────────┐
│ Reachable:                      │    │ Reachable:                 │
│  • pypi.org                     │    │  • registry.internal:5000  │
│  • registry.npmjs.org           │    │  • DOCKER_HOST (swarm)     │
│  • ghcr.io / docker.io          │    │  • internal services       │
│  • proxy.golang.org             │    │ Blocked / rate-limited:    │
│  • packagist.org                │    │  • everything in the left  │
│ Blocked:                        │    │    column                  │
│  • internal registry            │    │                            │
│  • internal swarm/k8s           │    │                            │
└─────────────────┬───────────────┘    └─────────────┬──────────────┘
                  │                                  │
                  └─────── user's laptop ────────────┘
                          (toggles VPN manually)
```

The user's laptop is the only thing that can see both worlds — but **never simultaneously**. So `docker build && docker push` in one shot is impossible unless one of the networks is configured to allow the missing traffic. The bridge: do the **network-bound** parts of the build off-VPN (where they work), keep the result locally, then switch network and push.

## The two stages

### Stage 1 — off-VPN: `docker buildx build --load`

`--load` instead of `--push` puts the resulting image in the **local Docker images store** rather than streaming it to a registry. This is the magic.

For this to work, the build must **not need on-VPN resources during the build itself**. Specifically:

- Any base image referenced via `FROM` or `COPY --from=` must be **already in the local image store** before the build starts. The `mirror-base-images` skill handles getting them mirrored, but the local-cache part is critical — buildx with the `docker` driver checks local images first and won't try to reach the (currently unreachable) internal registry. If the base image isn't in local cache, the build will hang for ~5 minutes trying to dial the registry, then fail.
- Package fetches (PyPI / npm / Go / etc.) all go to public registries → off-VPN, they work.

Pre-flight check before running stage 1: `docker image inspect <FROM-image>` for every `FROM` and `COPY --from=` line in the Dockerfile. If any return non-zero, abort and tell the user to reconnect VPN, `docker pull` the missing images from the internal mirror, then disconnect and retry. Failing fast here saves 5 minutes of buildx timeout.

### Stage 2 — on-VPN: `docker push` then deploy

The image now exists in the local Docker images store. Reconnect VPN. `docker push` streams it to the internal registry. Then the deploy step (swarm service update / k8s rollout / whatever) proceeds normally.

Pre-flight check before running stage 2: `docker image inspect <IMAGE_REF>` to confirm the user actually built locally first, and `docker --host <DOCKER_HOST> node ls` (or equivalent) to confirm VPN is up before attempting to push.

## What to do when invoked

1. **Identify the language ecosystem** the build is failing in. Read the Dockerfile to see what package manager runs (look for `uv sync`, `pip install`, `bun install`, `npm install`, `pnpm install`, `yarn install`, `go mod download`, `composer install`, `cargo build`, `bundle install`, `gem install`).

2. **Confirm there's no internal mirror available first.** Ask the user: *"is there an internal package mirror (Artifactory / Nexus / etc.) for `<ecosystem>` that's reachable on-VPN? If yes, configuring `<env var>` to point at it solves this permanently and you don't need the bridge dance."* The relevant env vars per ecosystem:

   | Ecosystem | Env var / config |
   |---|---|
   | Python (uv) | `UV_INDEX_URL`, `[[tool.uv.index]]` in `pyproject.toml` |
   | Python (pip) | `PIP_INDEX_URL`, `~/.pip/pip.conf` |
   | Node (npm/pnpm/yarn) | `npm_config_registry`, `.npmrc` |
   | Node (bun) | `BUN_CONFIG_REGISTRY`, `bunfig.toml`, `.npmrc` (read by Bun) |
   | Go | `GOPROXY`, `GOSUMDB`, `GOPRIVATE` |
   | PHP (Composer) | `composer config repos.packagist composer https://...` |
   | Rust (Cargo) | `[source.crates-io] replace-with = "private"` in `~/.cargo/config.toml` |
   | Ruby (Bundler) | `bundle config mirror.https://rubygems.org https://...` |

   Only proceed to the bridge dance if no mirror is available.

3. **Check whether project tooling already supports the bridge.** Many projects with this skill installed will have a `manual_deploy.sh` or similar with a `--stage build-local` / `--stage push-deploy` mode. `grep -rn '\-\-stage\|build-local\|push-deploy' scripts/` — if found, drive that. If not, fall back to walking the user through the raw commands below.

4. **Walk the user through the network-state switch explicitly.** Print the off-VPN commands, wait for them to confirm "done", tell them to switch VPN, print the on-VPN commands. Don't try to run both halves in one go — the user has to physically toggle VPN, which is your hard sync point.

## Raw commands (when no project script exists)

### Stage 1 — off-VPN

```bash
# Tag the image with the same SHA the on-VPN deploy will use.
SHORT_COMMIT=$(git rev-parse --short=7 <branch>)
IMAGE_REF=registry.internal:5000/<image-base>:${SHORT_COMMIT}

# Pre-flight: confirm base images are local.
grep -hE '^[[:space:]]*(FROM|COPY[[:space:]]+--from=)' <Dockerfile> \
  | sed -E 's/.*(--from=|FROM[[:space:]]+)//; s/[[:space:]]+AS[[:space:]]+.*//; s/[[:space:]].*//' \
  | grep -E '[:@]' \
  | while read -r ref; do
      docker image inspect "$ref" >/dev/null 2>&1 || echo "MISSING: $ref"
    done
# If any "MISSING" lines printed, abort and pull them while still on-VPN
# from the internal mirror, then disconnect and retry.

# DISCONNECT VPN.

# Build into local images store.
docker buildx build \
  -f <Dockerfile> \
  --platform=linux/amd64 \
  --load \
  -t "$IMAGE_REF" \
  .

# Sanity: image is in local store.
docker images "$IMAGE_REF"
```

### Stage 2 — on-VPN

```bash
# RECONNECT VPN.

# Pre-flight: confirm reachability.
docker --host "$DOCKER_HOST" node ls   # or equivalent for k8s/etc.

# Push the locally-built image.
docker push "$IMAGE_REF"

# Deploy (project-specific). For Docker Swarm:
docker --host "$DOCKER_HOST" service update \
  --image "$IMAGE_REF" \
  --env-add "DAGSTER_CURRENT_IMAGE=$IMAGE_REF" \
  ${STACK_NAME}_<service-suffix>
```

## Watch-outs

- **Buildx driver matters.** `--load` only works with the `docker` driver (the default in Docker Desktop). The `docker-container` driver refuses `--load` because its build cache lives in a separate container, not the host's image store. `docker buildx ls` to check; if needed, `docker buildx use default` or `docker buildx create --use` with `--driver docker`.
- **Multi-arch is harder.** `--load` only loads one platform; for a multi-arch image you'd need `docker buildx build --platform linux/amd64,linux/arm64 --output type=oci,dest=image.tar` then `docker load` or `skopeo copy` after switching network. Out of scope for this skill — the common case is single-arch.
- **PyPI auth.** `UV_INDEX_URL` with auth as `https://user:token@host/` works in env vars but should never be committed to the Dockerfile in clear text. Use `--secret` mounts or a build-arg that's only set in `.env.local`.
- **Python wheels with native code may pull during install.** `uv sync` of a project with C-extension deps (e.g. `psycopg2`, `cryptography` source builds) can pull from PyPI's CDN at multiple URLs, GitHub for source tarballs (PEP 508 `git+https://...` deps), and sometimes a sysroot package server. All those need to be reachable in the off-VPN stage. If the build still hangs off-VPN, isolate which URL is timing out by setting `RUST_LOG=trace` for uv or `PIP_VERBOSE=1` for pip.
- **The bridge is technical debt.** Every time it's used is a vote for fixing the systemic problem (internal package mirror for the failing ecosystem, or VPN egress allowlist for public registries). Mention this once when invoked, then solve the immediate problem — don't lecture.
