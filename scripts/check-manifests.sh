#!/usr/bin/env bash
# Renders what Argo CD will render and validates it. Needs no cluster.
set -euo pipefail
cd "$(dirname "$0")/.."
CRD_SCHEMAS='https://raw.githubusercontent.com/datreeio/CRDs-catalog/main/{{.Group}}/{{.ResourceKind}}_{{.ResourceAPIVersion}}.json'
validate() {
  kubeconform -strict -summary -kubernetes-version 1.36.0 -schema-location default \
    -schema-location "${CRD_SCHEMAS}" -skip AgentgatewayParameters
}
for values in values.yaml values-kind.yaml; do
  echo "platform (${values})"
  helm lint --quiet gitops/platform -f "gitops/platform/${values}"
  helm template platform gitops/platform -f "gitops/platform/${values}" | validate
done
for component in gateway model queues; do
  echo "${component}"
  kubectl kustomize "gitops/components/${component}" | validate
done
for script in scripts/*.sh; do bash -n "${script}"; done
if grep -rnP '\x{2014}' --include='*' --exclude-dir=.git .; then echo "em dash found" >&2; exit 1; fi
