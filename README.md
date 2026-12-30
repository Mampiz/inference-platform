<h1 align="center">inference-platform</h1>

<p align="center">
  Language models on Kubernetes that take a GPU only while somebody is asking.
</p>

<p align="center">
  <a href="https://github.com/Mampiz/inference-platform/actions/workflows/checks.yml"><img alt="checks" src="https://github.com/Mampiz/inference-platform/actions/workflows/checks.yml/badge.svg"></a>
  <a href="https://github.com/Mampiz/inference-platform/actions/workflows/e2e.yml"><img alt="e2e" src="https://github.com/Mampiz/inference-platform/actions/workflows/e2e.yml/badge.svg"></a>
  <img alt="Gateway API Inference Extension" src="https://img.shields.io/badge/Gateway%20API-InferencePool%20v1-326CE5?logo=kubernetes&logoColor=white">
  <img alt="Argo CD" src="https://img.shields.io/badge/GitOps-Argo%20CD-EF7B4D?logo=argo&logoColor=white">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
    <img src="docs/assets/architecture-light.svg" width="100%" alt="A request goes through llm-gateway and the inference gateway to one of up to three replicas, each with one GPU. An endpoint picker chooses the replica, KEDA scales on the queue, and Kueue admits batch jobs whole">
  </picture>
</p>

> [!NOTE]
> **What is real here.** The platform runs in CI, from an empty cluster, on every change. The GPUs are mock devices and the model server is a simulator, so it proves routing, queueing, scaling and scheduling. It proves nothing about throughput, GPU memory or the quality of an answer.

## Results

From a CI run on an empty cluster, with 13 applications installed by Argo CD:

| Question | Measured |
|---|---|
| Is a request lost when no replica is running? | No. 40 sent at once, 40 answered |
| How long does the first one wait? | 21.3 s, of which 10 s are the simulated load of the weights |
| Does it scale, and give the GPUs back? | From 0 to 3 replicas, and with no traffic to 0 replicas and 0 GPUs |
| Can a pod see a GPU that it did not claim? | No |
| What happens to a batch job one GPU over its quota? | None of its pods start, so it does not hold GPUs while it waits |

<p align="center">
  <img src="docs/assets/verify.gif" width="760" alt="Every check passes: GPU claims, API keys, scale to zero, 40 of 40 requests answered, metrics and gang scheduling">
</p>

<p align="center"><sub>Recorded from the log of a CI run. The figures are real, the waits are shortened.</sub></p>

## How it works

- **A request finds a replica that is free.** A plain Service spreads requests at random. Here an endpoint picker looks at the queue of each replica, and holds the request when there is none.
- **Zero is a normal state.** KEDA scales on requests waiting, not on CPU, which says nothing about how busy a GPU is. The held requests are the signal that starts the first replica.
- **GPUs are claimed, not counted.** The model asks for a device through Dynamic Resource Allocation. It asks the same way for a mock device and for a real one.
- **A distributed job starts whole or not at all.** Kueue counts the claims against a quota, so two half-started jobs cannot block each other.
- **Clients never see any of this.** They get a key and an OpenAI-compatible address from [llm-gateway](https://github.com/Mampiz/llm-gateway).

[ADR 0002](docs/adr/0002-components.md) has the reason for each component, and the ones that were rejected.

## Try it

It needs Docker, `kind`, `kubectl` and `helm`, and no GPU:

```bash
kind create cluster --config .github/kind/cluster.yaml
export KUBE_CONTEXT=kind-inference
make up
make verify
```

## Against the CNCF checklist

The [Kubernetes AI Conformance](https://github.com/cncf/k8s-ai-conformance) program defines what a cluster must do for AI workloads. This is a self-assessment, not a certification:

| Required | State |
|---|---|
| GPU access only by claim | Shown in CI |
| Pod autoscaling on AI metrics | Shown in CI |
| Metrics of the AI service | Shown in CI |
| Gang scheduling | Shown in CI |
| Advanced routing for inference | Partly: weighted and header routing are missing |
| An AI operator running reliably | Next |
| Cluster autoscaling, accelerator metrics | Need a cloud and a real GPU |

The [full table](docs/CONFORMANCE.md) goes requirement by requirement, recommended ones included.

## Documentation

- [Operations](docs/OPERATIONS.md): send a request, change a limit, find out why it does not answer
- [Conformance](docs/CONFORMANCE.md): what is shown, what is not, and why
- [ADR 0001](docs/adr/0001-separate-repository.md): why it is not part of [platform-infra](https://github.com/Mampiz/platform-infra)
- [ADR 0002](docs/adr/0002-components.md): the components, and what was left out
- [Contributing](CONTRIBUTING.md) and [security](SECURITY.md), with the known limits

## License

[MIT](LICENSE)
