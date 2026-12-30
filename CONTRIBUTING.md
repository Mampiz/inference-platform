# Contributing

1. Create a branch. Argo CD deploys what is pushed, so changes under `gitops/` are tested from the branch.
2. Run `make check`. It renders and validates every manifest, and needs no cluster.
3. Open a pull request. When `gitops/` or `scripts/` change, CI builds the whole platform on kind and runs `make verify`.

Where things go:

| Change | Place |
|---|---|
| A new component | One file in `gitops/platform/templates`, its version in `values.yaml`, its repository in `project.yaml`, and `EXPECTED` in `scripts/wait-apps.sh` |
| A new claim about what the platform does | A check in `scripts/verify.sh`, and its row in `docs/CONFORMANCE.md` |
| A decision with alternatives | A new file in `docs/adr` |

A claim without a check does not go in the README. Commits follow [Conventional Commits](https://www.conventionalcommits.org), one line, in the imperative.
