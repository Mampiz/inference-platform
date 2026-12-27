# Kubernetes AI Conformance

Where this platform stands against the [checklist for Kubernetes 1.37](https://github.com/cncf/k8s-ai-conformance/blob/main/docs/AIConformance-1.37.yaml). It is a self-assessment, not a certification: the program certifies products of vendors, and this one has never run on a real GPU.

"Shown" means `scripts/verify.sh` proves it in CI, on mock GPUs.

| Requirement | Level | State |
|---|---|---|
| `secure_accelerator_access` | MUST | Shown: only a pod with a claim sees a device |
| `pod_autoscaling` | MUST | Shown: 0 to several replicas on queue length |
| `ai_service_metrics` | MUST | Shown: model, router and gateway metrics in Prometheus |
| `ai_inference` | MUST | Partly: Gateway API routes the traffic. Weighted and header routing not shown |
| `gang_scheduling` | MUST | Shown: Kueue admits a job whole or starts none of its pods |
| `robust_controller` | MUST | Not yet |
| `cluster_autoscaling` | MUST | Needs a cloud |
| `accelerator_metrics` | MUST | Needs a real GPU |
| `advanced_inference_ingress` | SHOULD | Partly: an `InferencePool` with an endpoint picker serves the model. Cache-aware choice is configured, not shown |
| `disaggregated_inference` | SHOULD | Not yet |
| `workload_sandboxing` | SHOULD | Not yet |
| `driver_runtime_management` | SHOULD | Needs a real GPU |
| `gpu_sharing` | SHOULD | Not yet |
| `virtualized_accelerator`, `high_performance_networking` | SHOULD | Out of scope |
