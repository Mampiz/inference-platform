.PHONY: check up verify

## check: render and validate every manifest, no cluster needed
check:
	@scripts/check-manifests.sh

## up: install the platform on the cluster in KUBE_CONTEXT, which has no Argo CD
up:
	@scripts/bootstrap.sh && scripts/wait-apps.sh

## verify: prove that it works
verify:
	@scripts/verify.sh
