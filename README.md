# Windbinder — Git-focused README

## Overview

This repository contains small helper modules used by Windbinder/Windstorm to fetch artifact repositories, prepare execution workspaces, interact with Harbor and Minio, run basic JUnit checks, and update Windstorm thread state.

## High-level workflow

- Clone artifact repository referenced by an action into an `artifact/` folder (`git/clone.py`).
- Render templates and populate the execution `VOLUME` from the artifact (`windstorm/thread.py::template_render`).
- Package inputs/outputs and upload to Minio with retention and tags (`minio/bucket.py`).
- Create and initialize local git repositories when required (`git/repo.py::init`).
- Interact with Harbor to fetch artifact metadata and select platform digests (`harbor/artifact.py`).
- Authenticate to Keycloak (Windstorm) and obtain API tokens (`windstorm/authentication.py`).
- Check and copy JUnit XML reports found under the volume (`junit/files.py`).
- Submit dependent threads and update statuses via Windstorm/Windrunner endpoints (`windstorm/thread.py`).

## Key files and purpose

- `git/clone.py` — parse repo names, clone remote artifact repos, init local repo.
- `git/repo.py` — inspect repo tree, stage files, and list changed files since `HEAD`.
- `harbor/artifact.py` — retrieve artifact metadata and select linux/amd64 digests/config.
- `junit/files.py` — detect JUnit XML reports, scan for errors/failures, copy reports to `/tmp/digitalforge`.
- `minio/login.py` — return a configured Minio client.
- `minio/bucket.py` — normalize bucket names, create archives, upload with retention/tags.
- `windstorm/authentication.py` — get Keycloak token using client credentials.
- `windstorm/thread.py` — resolve dependencies, render templates, update thread/verification state, and submit dependent threads.
- `sample_action.py` — example `SAMPLE_ACTION` payload used by the helpers; shows expected keys and structure.

## Environment variables (observed)

The code reads configuration from an `env` module. The following names are used across modules:

- Git: `GITHOST`, `GITUSER`, `GITPASS`, `VOLUME`
- Harbor: `HARBORUSER`, `HARBORPASS`
- Minio: `MINIOHOST`, `MINIOUSER`, `MINIOTOKEN`, `MINIORETENTIONDAYS`
- Windstorm / Keycloak: `WINDSTORMAPICLIENT`, `WINDSTORMAPISECRET`, `KEYCLOAKHOST`, `KEYCLOAKREALM`
- API hosts: `WINDSTORMAPIHOST`, `WINDRUNNERHOST`

Make sure an `env.py` or equivalent runtime environment provides these.

## Usage notes

- These modules are small utilities rather than a single runnable CLI. Typical usage is from a runner that receives an `action` dictionary and calls into these helpers:

```python
from git import clone
repo = clone.clone(action)
```

- To render templates included in an artifact, ensure `artifact/` is populated and `VOLUME` points to the working directory; then call `windstorm/thread.py::template_render(action)`.

- For Minio uploads, call `minio/login.py::login_minio()` to obtain a `Minio` client, then use `minio/bucket.py::create_bucket(...)`.

## Testing and troubleshooting

- Many helpers perform network requests; verify connectivity to Harbor, Keycloak, and Minio first.
- JUnit parsing uses `junitparser` — ensure it is installed in the runtime environment.
- The code logs to stdout; check printed messages for API responses when debugging.

## Next steps / Suggestions

- Centralize configuration (e.g., `env.example`) and document required values.
- Add small integration scripts or unit tests that exercise cloning, template rendering, and Minio uploads in isolation.

---

This file documents the current git/Minio/Harbor/Windstorm helper modules; keep it updated when adding new helpers or changing env requirements.
