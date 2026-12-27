# inference-platform

Serves language models on Kubernetes: clients get a key and an OpenAI-compatible address, and GPUs are only taken while somebody is asking.

> **Status: early.** It runs in CI on mock GPUs and a simulated model server. No real GPU and no cloud yet. [CONFORMANCE.md](docs/CONFORMANCE.md) says what is proven and what is not.

```
client -> llm-gateway -> inference gateway -> model server, 0 to 3 replicas
          keys, limits     |          ^           one GPU each, by claim
                           v          |
                     endpoint picker  |      KEDA reads both queues
                     best replica, or wait until there is one
```

## Try it

On a cluster with no Argo CD, such as a new kind one:

```bash
kind create cluster --config .github/kind/cluster.yaml
export KUBE_CONTEXT=kind-inference
make up
make verify
```

While this repository is private, Argo CD also needs a credential to read it: see [e2e.yml](.github/workflows/e2e.yml).

`make verify` proves the claims. From a CI run on an empty cluster:

| Check | Result |
|---|---|
| 40 requests at once, with no replica running | All answered. The first after 20.7 s, cold start included, of which 10 s are the simulated load of the weights |
| Scaling | From 0 to 3 replicas and back to 0, with no GPU left in use |
| GPU isolation | A pod with no claim sees no device |
| Batch job one GPU over its quota | None of its pods start |

These are times of a simulator. They say how the platform reacts, not how fast a model is.

## Documents

- [Kubernetes AI Conformance](docs/CONFORMANCE.md): the checklist, requirement by requirement
- [ADR 0001](docs/adr/0001-separate-repository.md): why it is not part of platform-infra
- [ADR 0002](docs/adr/0002-components.md): the components, and what was left out

## License

MIT
