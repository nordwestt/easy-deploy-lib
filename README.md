# easydeploy-lib

Shared Bash infrastructure for **easy deploy** product repositories (Matrix Easy Deploy, OpenCloud Easy Deploy, and future kits).

## Usage in a product repo

Add as a git submodule at `easydeploy-lib/`:

```bash
git submodule add https://github.com/your-org/easydeploy-lib.git easydeploy-lib
git submodule update --init --recursive
```

In product scripts:

```bash
source "${SCRIPT_DIR}/easydeploy-lib/lib/init.sh"
source "${SCRIPT_DIR}/scripts/deps_config.sh"   # defines easydeploy_required_deps
```

Clone products with:

```bash
git clone --recurse-submodules <product-repo-url>
```

## Modules

| File | Purpose |
|------|---------|
| `lib/core.sh` | Colors, logging, `die` |
| `lib/env.sh` | Safe `.env` loading; strip parent `uv`/venv for nested kit apply |
| `lib/prompt.sh` | Interactive `ask` helpers |
| `lib/secrets.sh` | `generate_secret` |
| `lib/template.sh` | `{{KEY}}` template rendering |
| `lib/domain.sh` | Base domain from FQDN |
| `lib/docker.sh` | Compose helper, networks/volumes, Docker install, docker-group session |
| `lib/fs.sh` | `/var/lib/<service>` defaults; sudo mkdir + chown to invoking uid:gid |
| `lib/pkgman.sh` | OS package manager detection and installs |
| `lib/deps.sh` | Dependency check/install framework |
| `lib/init.sh` | Sources all modules above |
| `python/hostfs.py` | Same data-dir helper for kit `apply.py` |
| `python/update_lock.py` | Per-repo `update.lock` fingerprint (git, config, image IDs) |

## Product hooks

Defaults (always installed): `docker`, `docker-compose`, `openssl`, `curl`, `python3`, `borg`, `borgmatic`, `age`.

Define extra keys in `scripts/deps_config.sh` — they are **added** to the defaults, not replaced:

```bash
easydeploy_required_deps() {
    printf '%s\n' git
}
```

Optional override for package name mapping:

```bash
easydeploy_dependency_packages_for_manager() {
    local manager="$1" dep="$2"
    case "${manager}:${dep}" in
        apt-get:git) echo "git" ;;
        *) return 1 ;;
    esac
}
```

Return 1 from the override to fall back to built-in mappings in `lib/deps.sh`.

## Versioning

Tag releases as `v0.1.0`, etc. Product repos pin the submodule commit and bump in dedicated commits.

Tag releases as `v0.1.0`, etc. Product repos pin the submodule commit and bump in dedicated commits.

Optional (recommended for this repo):

```bash
git config core.hooksPath .githooks
```

The `prepare-commit-msg` hook removes `Co-authored-by:` lines from commit messages.

## Pinning a new lib commit in a product repo

The submodule pointer is updated **inside** the submodule checkout, not with `git merge` on the product repo.

```bash
# From the standalone easydeploy-lib repo (after your commit):
LIB_SHA=$(git rev-parse HEAD)

# In matrix-easy-deploy or opencloud-easy-deploy:
cd easydeploy-lib
git fetch origin main   # or: git fetch ../easydeploy-lib main when using a local sibling clone
git checkout "$LIB_SHA"    # prefer: git checkout main after fetch if main points at the release
cd ..
git add easydeploy-lib
git commit -m "chore: bump easydeploy-lib"
```

After `git checkout "$LIB_SHA"`, the submodule may show **detached HEAD**. That is normal when the parent pins a specific commit. To work on `main` inside the submodule while staying at that commit:

```bash
cd easydeploy-lib
git checkout main        # only if main is at the same commit as the pin
```

If `main` is behind, run `git fetch` and `git merge --ff-only origin/main` (or reset `main` to the pinned SHA: `git branch -f main HEAD && git checkout main`).

If `git checkout "$LIB_SHA"` fails with `unable to read tree`, the nested `easydeploy-lib` clone does not have that commit yet — run `git fetch` in `easydeploy-lib/` first.

## Release archives

When building source tarballs, initialize submodules first:

```bash
git submodule update --init --recursive
git archive --format=tar.gz --prefix=my-product/ HEAD easydeploy-lib
# Or use a script that copies easydeploy-lib into the archive tree.
```

GitHub’s default “Source code” zip for a tag does **not** include submodule contents unless you bundle them explicitly.

## Licence

Copyright (C) 2026 OpenComp ApS.

This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version. See [LICENSE](LICENSE).

SPDX-License-Identifier: AGPL-3.0-or-later

This repository contains deployment tooling only. The software it installs (container images) is licensed by its own authors under their own terms.
