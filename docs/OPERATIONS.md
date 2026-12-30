# Operations

How to look at the platform, change it and find out why it does not answer. Every command assumes `KUBE_CONTEXT` is set, as in the README, and this shortcut:

```bash
k() { kubectl --context "$KUBE_CONTEXT" "$@"; }
```

Changes go through Git. Argo CD undoes what is edited by hand, except the replicas of the model, which belong to KEDA.

## Send a request

The key is generated on the first install and lives only in the cluster:

```bash
k -n llm-gateway port-forward svc/llm-gateway 8080:80 &
KEY=$(k -n llm-gateway get secret llm-gateway-credentials -o jsonpath='{.data.GATEWAY_API_KEYS}' | base64 -d | cut -d: -f2-)
curl http://127.0.0.1:8080/v1/chat/completions \
  -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' \
  -d '{"model":"demo-llm","messages":[{"role":"user","content":"hi"}]}'
```

After an idle period the first answer takes about 20 seconds: a replica is starting. The client must be willing to wait that long.

## See what is running

| Question | Command |
|---|---|
| Is everything installed? | `scripts/wait-apps.sh` |
| How many replicas has the model? | `k -n inference get deployment demo-llm` |
| Why that many? | `k -n inference describe scaledobject demo-llm` |
| Who has a GPU? | `k get resourceclaims -A` |
| Which batch jobs are waiting, and why? | `k -n batch get workloads` and then `describe` |

## Change something

| Change | Where |
|---|---|
| Limits of scale, or how fast it goes back to zero | `minReplicaCount`, `maxReplicaCount` and `cooldownPeriod` in `gitops/components/model/autoscaling.yaml` |
| Requests that one replica serves at once | `--max-num-seqs` in `gitops/components/model/model.yaml` |
| GPUs for batch work | `nominalQuota` in `gitops/components/queues/queues.yaml` |
| Requests per second of each client | `rateLimit` in `gitops/platform/templates/llm-gateway.yaml` |
| Version of a component | `versions` in `gitops/platform/values.yaml` |

Two things have to stay in step:

- **The maximum of replicas plus the batch quota cannot be more than the GPUs that exist.** Here it is 3 plus 2, out of 5. Above that, the served model can find no GPU left when it scales.
- **Timeouts grow towards the client.** The router holds a request for up to 180 s, and the route and llm-gateway wait 200 s. If an outer one is shorter, the client gets an error while a replica is starting.

## When it does not answer

| Symptom | Look at | Usual cause |
|---|---|---|
| `401` | The key in `llm-gateway-credentials` | Wrong key, or the pod started before the secret changed. Restart `llm-gateway` |
| `429` | `llmgw_rate_limited_total` | The client is over its rate |
| Waits, then an error | `k -n inference get pods` | No replica became ready within 180 s |
| The model pod is `Pending` | `k -n inference describe pod -l app=demo-llm` | No free GPU: compare the claims with what the node has |
| Replicas stay at zero with requests waiting | `k -n inference describe scaledobject demo-llm` | KEDA cannot reach Prometheus, or the metric is missing |
| Replicas never go back to zero | The two queries in `autoscaling.yaml` | A client is still sending: a health probe that asks for completions counts as traffic |
| A batch job never starts | `k -n batch describe workloads` | It asks for more GPUs than the quota, or another job holds them |

The logs that matter are those of the router, which decides, and of the gateway, which carries the request:

```bash
k -n inference logs deploy/demo-llm-epp --tail=60
k -n inference logs deploy/inference --tail=40
```

## Moving to real GPUs

This has not been done yet. What is known to change:

1. Set `mockGPUs.enabled` to `false` and install the Dynamic Resource Allocation driver of the vendor.
2. Replace `gpu.example.com` in the claim templates with the device class of that driver.
3. Replace the simulator image with a model server, and measure how long the weights take to load. The timeouts above depend on it.
