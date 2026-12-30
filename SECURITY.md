# Security

Report a vulnerability through [private reporting on GitHub](https://github.com/Mampiz/inference-platform/security/advisories/new), not in a public issue.

## What this repository handles

- **Client keys.** They are generated in the cluster on the first install and are never in Git. [llm-gateway](https://github.com/Mampiz/llm-gateway) checks them.
- **GPU access.** A pod sees a device only when it claims it. CI checks both sides on every change.
- **Batch quota.** Jobs in the `batch` queue cannot take the GPUs reserved for the served model.

## Known limits

- **The model has no authentication of its own.** The inference gateway is only reachable inside the cluster, but there are no network policies, so any pod can call it and skip the keys.
- **Traffic inside the cluster is not encrypted.**
- **Argo CD deploys with full rights over the cluster.** Whoever can write to this repository controls it.
- **The quota covers the `batch` namespace, not the others.** A pod elsewhere can claim a GPU without passing through Kueue.
- **This is a portfolio project.** The GPUs and the model are simulated, and nobody is on call.
