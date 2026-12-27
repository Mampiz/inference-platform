# ADR 0002: What serves the models

Status: accepted, 2026-12-27

## Context

The target is the [Kubernetes AI Conformance](https://github.com/cncf/k8s-ai-conformance) checklist: it says what a cluster must do for AI workloads without naming products, and it is what vendors are measured by. Everything also has to run in CI without a GPU.

## Decision

| Need | Choice | Why |
|---|---|---|
| Keys, limits and fallback per client | [llm-gateway](https://github.com/Mampiz/llm-gateway) | Already does it, and knows nothing about Kubernetes |
| Routing to replicas | Gateway API with an `InferencePool`, implemented by agentgateway | A standard API with several implementations, so this one can be replaced |
| Choosing the replica | llm-d Router | The endpoint picker moved there from the Gateway API project. It looks at queues and cached prefixes, and holds requests while there is no replica |
| GPUs | Dynamic Resource Allocation | Stable in Kubernetes, and the model asks for a device the same way with the mock driver and with a real one |
| Autoscaling | KEDA on queue length | CPU says nothing about how busy a GPU is, and the HorizontalPodAutoscaler alone does not go to zero |
| Batch jobs | Kueue | Admits a distributed job whole or not at all, and counts the devices of a claim against a quota |
| Model server in CI | llm-d-inference-sim | It has the API, the queue and the metrics of vLLM, on 50m of CPU |

## Alternatives rejected

- **KServe.** It would generate the Deployment, the route and the autoscaler from one resource. With one model that hides the parts this repository is about. It becomes the better choice when other teams deploy their own models.
- **A plain Service in front of the model.** It spreads requests at random. A model server with a long queue gets as many as an idle one, and a request arriving at zero replicas fails.
- **Knative for scaling to zero.** Another ingress and another autoscaler, for something the router already allows.

## Consequences

- The simulator proves routing, queueing and scaling. It proves nothing about throughput, GPU memory or the quality of an answer. Those need real hardware.
- The first request after an idle period waits for a cold start. With real weights that is minutes, not seconds, and a floor of one replica may be worth its cost.
