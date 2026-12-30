# What creates a Pod network

A newly scheduled Pod has a node, but still needs a place to run and a network. **CNI**, the Container Network Interface, describes how software asks a network plugin to connect a container environment. A plugin is a program that performs this work. Products such as Cilium and Calico also run agents and controllers that maintain routes, policy or other settings after setup.

## From scheduling to a usable interface

1. The kubelet on the chosen node asks a container runtime such as containerd to prepare the Pod sandbox through the Container Runtime Interface, or CRI.
2. On a typical Linux node the runtime prepares a network namespace. Its CNI integration loads a configuration, often from `/etc/cni/net.d`. Plugin binaries are commonly under `/opt/cni/bin`. Both paths can vary.
3. The runtime invokes the configured plugins. It passes a command such as `ADD`, an interface name and the sandbox details. A plugin can ask an IP address manager for an address, set routes, connect the interface and return the result.
4. A chained setup passes results from one plugin to the next. A later plugin might set bandwidth limits. The runtime reports network information and starts normal containers.
5. When the sandbox goes away, `DEL` removes the attachment and releases resources. `CHECK` can validate a setup when supported. Newer specifications also define `STATUS` for readiness and `GC` for unused resources. Runtime and plugin support varies.

A working `ADD` does not prove a later network policy permits traffic. Also, the Pod DNS settings are normally built from the kubelet configuration and Pod settings. The CNI plugin does not answer Kubernetes Service DNS queries.

## Install with an explicit plan

Follow [the lab setup](../labs/README.md) for the full install. The kind configuration omits its built-in network. We then give Cilium the Pod ranges assigned through Kubernetes. Helm loads a chart, which is a packaged set of templates, and records an installation as a release. Read the values used by the release before changing it.

```bash
helm list -n kube-system
helm get values cilium -n kube-system
kubectl -n kube-system get ds cilium -o wide
kubectl get pods -n kube-system -o wide
docker exec ckne-worker ls /etc/cni/net.d
docker exec ckne-worker ls /opt/cni/bin
```

One healthy agent per intended node is a good start. Confirm the DNS deployment and test a new Pod. An old Pod may work even though every new sandbox on its node fails.

## Read failures in order

| Observation | First place to look |
|---|---|
| No node is assigned | Scheduling events, resources and node labels |
| FailedCreatePodSandBox and missing plugin | Actual binary name and search path on that node |
| Error allocating an IP | Free addresses and block allocation |
| Agent ready but cross-node traffic fails | Route, tunnel, policy and MTU |
| ImagePullBackOff | Registry access and image name, using the node path |

Use `kubectl -n ckne describe pod client` to see events. Never edit plugin configuration across all nodes to investigate one bad sandbox. Compare a working node first. For a production migration plan compatibility, staged drains, rollback and recreation of affected Pods.

**Check yourself.** Could two plugins be intentional? Yes. A planned chain has a defined order. Two competing primary configurations can give new Pods the wrong network.

[CNI specification](https://www.cni.dev/docs/spec/) · [Cilium on kind](https://docs.cilium.io/en/stable/installation/kind/)

---

**02 / 26** · Core Infrastructure and CNI · [Previous lesson](01-pod-network.md) · [Course index](../README.md) · [Next lesson](03-ipam.md)
