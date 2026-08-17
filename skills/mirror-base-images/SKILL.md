---
name: mirror-base-images
version: 1.0.0
description: "Mirror a Docker base image (Docker Hub / ghcr / quay) to a private internal registry to bypass anonymous-pull rate limits or VPN-firewalled upstreams. Use when the user hits 'toomanyrequests' on docker.io, 'i/o timeout' on ghcr.io / quay.io / public.ecr.aws, or when they say 'mirror this image to our registry'. Multi-stage workflow: pull off-VPN (or wherever upstream is reachable), retag, switch network, push to internal registry. Triggers on 'mirror image', 'docker hub rate limit', 'ghcr blocked', 'pull through cache', 'internal registry mirror'."
author: ffinlo
---

# /mirror-base-images — mirror upstream Docker images to an internal registry

## When to use

- The user hits **Docker Hub anonymous pull rate limits** (`toomanyrequests`) and `docker login` either isn't viable or isn't enough.
- The user is on a corporate VPN that **firewall-blocks** public registries (ghcr.io, quay.io, public.ecr.aws), so builds can't reach the upstream during the `FROM` / `COPY --from=` resolution step.
- The user wants `Dockerfile`s to be **self-contained inside their internal network** so future outages of public registries don't break CI.
- They've said something like *"mirror this image to our registry"* or *"can we put X up in our registry"*.

The whole point is to break the "build host needs simultaneous access to upstream + internal" requirement — by separating the **pull** (upstream-reachable) from the **push** (internal-reachable) into two stages with a network-context switch in between.

## Why it's a multi-stage workflow

Public upstream registries and corporate internal registries are usually on **mutually-exclusive networks** from the user's perspective:

| Network state | Can pull from `docker.io`/`ghcr.io` | Can push to `registry.internal:5000` |
|---|---|---|
| Off VPN (home/personal) | ✅ | ❌ |
| On VPN (corporate) | ⚠️ rate-limited or firewall-blocked | ✅ |

So the tool has to **drive a network-state switch in the middle**. There's no way around it from inside one shell session — the user must physically toggle VPN. Your job is to (a) line up commands they can run before the switch, (b) tell them when to switch, (c) line up commands for after.

## Core workflow

Always confirm these inputs before running anything:

1. **Source image + version.** Don't mirror `:latest` if avoidable — pin to a specific version tag for reproducibility. If the user says "latest stable", look it up via the upstream's release feed (GitHub releases API for ghcr-hosted projects, Docker Hub Hub API for docker.io tags) and pin to that resolved version. Tell the user the version you picked.
2. **Destination registry + path.** Common conventions: `<registry>/mirror/<upstream-path>` or `<registry>/mirror/<image-base>`. Read existing Dockerfiles in the repo for prior art before inventing one.
3. **Target architecture.** Most teams build a single arch (`linux/amd64`); pin `--platform` so you don't accidentally pull arm64 on an Apple Silicon host and push the wrong arch to the registry.

### Stage 1 — Off VPN (pull + retag)

Have the user disconnect from VPN first. Then:

```bash
SRC=ghcr.io/astral-sh/uv:0.11.8                                 # upstream, version-pinned
DST=registry.internal:5000/mirror/uv:0.11.8                     # internal, same version

docker pull --platform=linux/amd64 "$SRC"
docker tag "$SRC" "$DST"
```

After tagging, **don't push yet** — VPN is required for that. Print a clear "✅ pulled and tagged. Now reconnect VPN, then run stage 2."

### Stage 2 — On VPN (push)

```bash
docker login registry.internal:5000     # only first time, or after token expiry
docker push registry.internal:5000/mirror/uv:0.11.8
```

Verify it landed:

```bash
docker manifest inspect registry.internal:5000/mirror/uv:0.11.8 >/dev/null && echo "✅ in registry"
```

### Stage 2.5 — On VPN (digest realignment — easy to forget, hard to debug)

`docker tag` + `docker push` is an asymmetric operation: when you tag a multi-arch upstream image (e.g. `ghcr.io/astral-sh/uv:0.11.8`, which is a manifest *list* covering many platforms) and push *only one platform*, the registry stores a **new single-arch manifest with a new digest**. The local image's stored manifest, however, still points at the **original multi-arch digest** from the upstream pull. They diverge.

This bites later: when a `docker buildx build` resolves `FROM registry.internal:5000/mirror/uv:0.11.8`, BuildKit reads the digest from the locally cached image (the upstream digest), then tries to verify or pull blobs *by that digest* from the registry — which doesn't have it. Off-VPN, the resolve hangs for ~80 seconds before failing. On-VPN, it works after a slow round-trip. Either way it's wasteful.

The fix is one extra command after the push, while still on VPN:

```bash
docker pull registry.internal:5000/mirror/uv:0.11.8
docker pull registry.internal:5000/mirror/python:3.13-slim-bookworm
```

This re-fetches the manifest from the internal registry (essentially a no-op data-wise — the layers are already local) but updates the locally cached image's stored digest to match the registry's. Subsequent builds resolve `FROM` from local cache cleanly.

Always do this immediately after the push, before disconnecting VPN. Cheap; turns a footgun into a non-issue.

### Stage 3 — Update Dockerfiles to use the mirror

**Drop-in syntax** — same image, different prefix, same image content (BuildKit verifies blob digests). For `FROM`:

```diff
-FROM python:3.13-slim-bookworm
+FROM registry.internal:5000/mirror/python:3.13-slim-bookworm
```

For `COPY --from=` (multi-stage builds pulling a binary out of another image):

```diff
-COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
+COPY --from=registry.internal:5000/mirror/uv:0.11.8 /uv /bin/uv
```

Note the version pin in the new line — this is a good moment to convert any floating `:latest` references into pinned versions, since the mirror gives you a stable target. **Do this for every Dockerfile in the repo that referenced the upstream**, not just the one the user is building right now. Use `grep -rn` to find them.

## Multi-arch (when needed)

If the project ever builds for multiple platforms (e.g. `linux/amd64,linux/arm64`), single-platform `docker pull` only captures one variant. Use `docker buildx imagetools create` instead — it copies the **full multi-arch manifest list** in a single command:

```bash
docker buildx imagetools create \
  --tag registry.internal:5000/mirror/uv:0.11.8 \
  ghcr.io/astral-sh/uv:0.11.8
```

**Caveat: this streams blobs through the client**, so the client needs reachability to **both** registries during the operation. That's exactly the constraint the mirror is meant to solve, so usually `imagetools create` only works from a build host that lives behind both networks (a CI runner, a bastion, etc.) — not the user's laptop on a corporate VPN.

If the user's only option is the laptop, fall back to `docker save` / `docker load` as a manual bridge:

```bash
# Off VPN (per-arch, repeat for each arch needed)
docker pull --platform=linux/amd64 "$SRC"
docker save -o uv-amd64.tar "$SRC"
docker pull --platform=linux/arm64 "$SRC"
docker save -o uv-arm64.tar "$SRC"

# On VPN — load each tar, retag, push
docker load -i uv-amd64.tar
docker load -i uv-arm64.tar
# (Then either push each as a single-arch tag, or use `docker manifest create`
# to build a manifest list referencing both pushed digests.)
```

For most teams that build only `linux/amd64`, **skip all of this** — the simple `docker pull --platform=linux/amd64` flow is enough.

## Pinning policy

- **Always pin a version** in mirrored tags. `:latest` on a mirror is an invitation to silently rewrite it later — destroying reproducibility for any image that referenced it.
- **Optionally also push as `:latest`** as a moving alias for convenience, but never reference `:latest` from a Dockerfile that's expected to build identically over time.
- **For maximum reproducibility**, mirror by content digest:
  ```bash
  docker pull --platform=linux/amd64 ghcr.io/astral-sh/uv:0.11.8
  DIGEST=$(docker inspect --format='{{index .RepoDigests 0}}' ghcr.io/astral-sh/uv:0.11.8 | cut -d@ -f2)
  docker tag ghcr.io/astral-sh/uv:0.11.8 registry.internal:5000/mirror/uv:0.11.8
  docker push registry.internal:5000/mirror/uv:0.11.8
  # Then in the Dockerfile, reference by digest, not tag:
  # COPY --from=registry.internal:5000/mirror/uv@sha256:abc123… /uv /bin/uv
  ```
  Digest references are immutable — even if the tag is later rewritten, the build still pulls the exact bytes you mirrored.

## Things to check before running

- **Registry auth.** Has the user run `docker login <registry>` for the destination? Check by trying `docker manifest inspect` against any image already in that registry. If it errors with `unauthorized`, tell them to log in first.
- **Insecure registry config.** If the destination registry serves plain HTTP (e.g. `registry.internal:5000`), the user's Docker daemon needs it listed under `insecure-registries` in `~/.docker/daemon.json` (Linux) or in Docker Desktop's "Docker Engine" settings (macOS/Windows). Symptom if missing: `http: server gave HTTP response to HTTPS client`.
- **Existing prior art.** `grep -rn "<registry-host>/mirror" .` to see if there's an established mirror path convention in the repo. Match it.
- **Cleanup.** After pushing, the local `docker.io/.../<image>` tag is still on the user's machine. Optional: `docker rmi <upstream-tag>` to keep things tidy, but it's harmless to leave.

## Things NOT to do

- **Don't** mirror just so a `Dockerfile` builds *once* — that's a workaround for a deployment, not the right reason to introduce a mirror. If the user's hitting the limit on a one-off build, suggest `docker login` (free Hub account = 200/6h) or warming the local layer cache off-VPN first.
- **Don't** invent a new path convention. If the repo already uses `<registry>/mirror/<x>`, don't switch to `<registry>/upstream/<x>` because you think it reads better.
- **Don't** push `:latest` from the mirror without also pinning a version. Tags are mutable; pins are not.
- **Don't** automate a periodic re-mirror as a sub-task unless the user asks for it. That's a separate piece of work (typically a CI cron job or a tool like `regsync`/`dragonfly`/`distribution-spec`'s pull-through cache) and worth its own discussion.

## When to suggest a permanent solution instead

If the team is mirroring images by hand more than once or twice, this is a sign the long-term answer isn't *more manual mirrors* — it's a **registry pull-through cache** or **a scheduled mirror sync job**. Tools to mention:

- **`distribution`'s native proxy mode** — set `proxy.remoteurl: https://registry-1.docker.io` in the registry's config, and it acts as a transparent caching mirror.
- **`regsync`** (regclient) — config-file-driven sync, easy to run as a CronJob in K8s or a scheduled GitHub/Bitbucket Pipelines job.
- **Harbor / JFrog Artifactory / GitHub Packages** — full-fat artifact stores with built-in pull-through proxying. Heavier setup but solves a wider category of problems.

Mention these once, briefly, after solving the immediate need. Don't push them — let the user prioritise.
