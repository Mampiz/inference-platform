# ADR 0001: The inference platform lives in its own repository

Status: accepted, 2026-12-27

## Context

[platform-infra](https://github.com/Mampiz/platform-infra) builds a cluster and the services every team needs. Serving models adds about ten components, most of them young and changing every month.

## Decision

A separate repository, installed as one Argo CD Application on top of platform-infra. It uses what is already there (Argo CD, Prometheus) and can also bring its own, which is how CI runs it on an empty cluster.

## Alternatives rejected

- **One more phase of platform-infra.** Its end-to-end run already asks for 91% of the CPU of a CI runner, so both could not be tested together. It would also tie the release of a stable platform to projects that move their code between repositories.
- **A fork or a copy of platform-infra.** Two copies of the same cluster code drift apart.

## Consequences

- Each repository is tested alone. Nothing tests both together yet: that needs a larger runner or a real cluster.
- Names shared with platform-infra are a contract: the `argocd` namespace and the Prometheus service `monitoring-prometheus` in `monitoring`.
