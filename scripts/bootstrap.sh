#!/usr/bin/env bash
# Installs Argo CD and the root Application on a cluster that has neither. On
# platform-infra Argo CD already exists and this script is not used.
# Usage: KUBE_CONTEXT=kind-inference REVISION=main scripts/bootstrap.sh
set -euo pipefail
cd "$(dirname "$0")" && source ./lib.sh
REPO_URL="${REPO_URL:-https://github.com/Mampiz/inference-platform.git}"
REVISION="${REVISION:-main}"

# Client keys are generated here and never leave the cluster. The upstream key is
# a placeholder: llm-gateway wants one, and the in-cluster gateway ignores it.
k create namespace llm-gateway --dry-run=client -o yaml | k apply -f - >/dev/null
if ! k -n llm-gateway get secret llm-gateway-credentials >/dev/null 2>&1; then
  k -n llm-gateway create secret generic llm-gateway-credentials \
    --from-literal=GATEWAY_API_KEYS="demo:gw_$(openssl rand -hex 24)" \
    --from-literal=OPENAI_API_KEY=unused-in-cluster \
    --from-literal=OPENAI_BASE_URL=http://inference.inference/v1
fi

helm upgrade --install argocd argo-cd --repo https://argoproj.github.io/argo-helm --version 10.20.14 \
  --kube-context "${KUBE_CONTEXT}" --namespace argocd --create-namespace \
  --values argocd-values.yaml --wait --timeout 5m >/dev/null
echo "argo cd is ready"

k apply -f - <<MANIFEST
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: inference-platform
  namespace: argocd
spec:
  project: default
  destination:
    server: https://kubernetes.default.svc
    namespace: argocd
  source:
    repoURL: ${REPO_URL}
    targetRevision: "${REVISION}"
    path: gitops/platform
    helm:
      valueFiles: [${VALUES:-values-kind.yaml}]
      valuesObject:
        source:
          repoURL: ${REPO_URL}
          targetRevision: "${REVISION}"
  syncPolicy:
    automated: { prune: true, selfHeal: true }
    retry: { limit: 10, backoff: { duration: 5s, factor: 2, maxDuration: 1m } }
MANIFEST
