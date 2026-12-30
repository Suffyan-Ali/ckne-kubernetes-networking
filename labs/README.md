# Your Ubuntu network lab

This is a disposable IPv4 cluster called `ckne`. Run commands from the repository root in Bash. The cluster has two workers. Each holds one server so you can compare a local path with a remote one. A single-worker cluster leaves the second server Pending by design.

**No cluster yet?** Start with the [offline evidence exercise](../practice/case.md). You only need Python 3. For the live labs, use an Ubuntu laptop with internet access, cgroup v2, Docker Engine, kind, kubectl and Helm. Run `docker info` as your regular user. If permission is denied, follow the Docker instructions for your installation. Access to the Docker daemon is powerful. Use a personal lab machine.

## 1. Prepare the tools

Use the installation instructions for your CPU type. `x86_64` normally means amd64, and `aarch64` means arm64. Use [Docker for Ubuntu](https://docs.docker.com/engine/install/ubuntu/), [kind](https://kind.sigs.k8s.io/docs/user/quick-start/), [kubectl](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/) and [Helm](https://helm.sh/docs/intro/install/). Match kubectl to your cluster minor version where possible. Use a supported combination from the [kind releases](https://github.com/kubernetes-sigs/kind/releases) and [Cilium compatibility table](https://docs.cilium.io/en/stable/network/kubernetes/compatibility/). The example uses the Cilium kind guide and keeps kube-proxy.

```bash
uname -m
docker info --format '{{.ServerVersion}} {{.CgroupVersion}}'
kind version
kind get clusters
kubectl version --client
helm version
ip route
```

Check that the name `ckne` is unused. Check your VPN, LAN and Docker ranges. If any overlap with `10.244.0.0/16` or `10.96.0.0/12`, choose two unused private ranges in [kind.yaml](kind.yaml) before creating the cluster. Keep them separate from one another.

## 2. Build the cluster

This example pairs kind v0.31.0 with its Kubernetes v1.35.0 node image in an isolated learning environment. For a new long-lived setup, select an updated image and matching kind release using the links above. Do not use a production kubeconfig. Keep this terminal open.

```bash
export KUBECONFIG="$(mktemp -d)/ckne.kubeconfig"
echo "$KUBECONFIG"
kind create cluster --name ckne --config labs/kind.yaml \
  --image kindest/node:v1.35.0@sha256:452d707d4862f52530247495d180205e029056831160e22870e37e3f6c1ac31f
kubectl config current-context
kubectl get nodes
```

The context must be `kind-ckne`. In another terminal, set `KUBECONFIG` to the printed file path first. The nodes can be NotReady because the configuration deliberately disables the default network. If kind creation itself fails, check Docker, disk space, the image pull and cgroup support first.

```bash
helm install cilium oci://quay.io/cilium/charts/cilium --version 1.20.6 \
  --namespace kube-system --set image.pullPolicy=IfNotPresent \
  --set ipam.mode=kubernetes
kubectl -n kube-system rollout status ds/cilium --timeout=5m
kubectl wait node --all --for=condition=Ready --timeout=5m
kubectl -n kube-system rollout status deployment/coredns --timeout=3m
kubectl get nodes -o wide
```

If the agent fails, inspect `kubectl -n kube-system describe ds cilium` and `kubectl -n kube-system logs ds/cilium -c cilium-agent --tail=60`. A missing kernel feature and a failed image download have different fixes. Avoid installing another primary network over this one.

## 3. Prove the starting state

```bash
kubectl apply -f labs/base.yaml
kubectl -n ckne get pods -o wide
bash labs/check.sh base
kubectl -n ckne get svc,endpointslice
```

Expect two different server names across the **direct IP** tests. Both clients should also reach `web`. A single call to the Service only proves one backend worked. The script checks DNS, the VIP and both Pod IPs. If a test fails, check [the fault guide](../notes/11-service-failure.md) before adding any policy.

## 4. Pick one experiment at a time

| Goal | Where to go | What you should see |
|---|---|---|
| Stop one server receiving traffic | [Readiness](../notes/08-endpoints.md) | One endpoint becomes unready |
| Compare headless and regular DNS | [Name lookup](../notes/09-dns.md) | Different sets of IPs |
| Break and fix a selector | [Service investigation](../notes/11-service-failure.md) | DNS works throughout |
| Separate reader and visitor | [NetworkPolicy](../notes/18-policy.md) | Only the reader can fetch a page |
| Add a proxy and hostname | [HTTPRoute](../notes/10-gateway.md) | Correct host returns a server name |
| Add HTTPS | [Certificate lab](../notes/20-tls.md) | Client validates the name and trust chain |

After each test, follow its reset step. Run `bash labs/check.sh base` again. Only apply the named files. The [advanced examples](../examples/README.md) require extra components. Applying every file recursively would mix incompatible experiments.

## 5. Clean up

Use `kind get clusters` and confirm this is the disposable cluster you created. Deleting the cluster removes its workloads and data. Delete it only when you are finished.

```bash
kind delete cluster --name ckne
unset KUBECONFIG
```

The temporary directory was created just for this session. Remove that empty directory if desired. The [upstream cluster guide](https://docs.cilium.io/en/stable/installation/kind/) explains the optional Cilium CLI connectivity tests.
