# How a Service IP reaches a real server

A Deployment replaces a failed Pod. Its new IP is different. Clients can keep using the same Service. How does the next connection find the new address?

## Two kinds of work

The **control plane** records the desired state. For a selector-based Service the EndpointSlice controller watches matching Pods. It publishes their addresses, ports and conditions in objects called EndpointSlices. A Service proxy watches those objects and Services. It programs each node's forwarding behavior.

The **data plane** handles the real traffic. In a common kube-proxy setup the Linux kernel does this work. A request does not pass through the Kubernetes API server, etcd or the kube-proxy process itself on every packet.

```mermaid
flowchart TD
  A["Service and EndpointSlices"] -->|Watch| B["Node agent"]
  B -->|Program| C["Kernel forwarding state"]
  D["Client opens TCP to VIP port 80"] --> C
  C --> E["Web Pod A port 8080"]
  C --> F["Web Pod B port 8080"]
```

Imagine traffic from `10.244.1.8:41000` to `10.96.3.10:80`. The node selects `10.244.2.9:8080`. In a typical NAT implementation it rewrites the destination address and port. This is **DNAT**. Connection tracking, often called conntrack, remembers the flow so matching replies appear to come from the expected Service address. **SNAT** changes the source and may be needed on some other paths.

## Which implementation is running?

| Mechanism | How to think about it | Useful inspection |
|---|---|---|
| iptables | Rules and chains choose an endpoint for a new flow | `iptables-save -t nat` |
| nftables | Native Linux rules and sets implement forwarding | `nft list ruleset` |
| IPVS | Older kernel virtual server mode, now deprecated in Kubernetes | `ipvsadm -Ln` if available |
| eBPF replacement | Kernel programs and maps may select a backend at a socket or packet hook | Cilium agent service list and flow logs |

iptables commands can use an nft compatibility layer. That alone does not prove kube-proxy is configured in native nftables mode. Cilium can coexist with kube-proxy or replace it depending on configuration.

```bash
kubectl -n kube-system get ds
kubectl -n kube-system get configmap kube-proxy -o yaml
kubectl -n ckne get svc web -o wide
kubectl -n ckne get endpointslices -l kubernetes.io/service-name=web -o wide
kubectl -n kube-system logs ds/kube-proxy --tail=60
```

If the ConfigMap is missing, identify the provider before drawing conclusions. With Cilium, use `kubectl -n kube-system exec ds/cilium -c cilium-agent -- cilium-dbg status`. Inspect the agent on the affected node if nodes disagree.

**Why one busy backend?** A long-lived TCP connection can carry many HTTP requests. One HTTP/2 connection can carry many streams. A Layer 4 decision usually sticks for that connection. Compare brand-new connections and check client affinity before assuming a balancing fault.

[Virtual IPs and Service proxies](https://kubernetes.io/docs/reference/networking/virtual-ips/) · [Cilium replacement](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/)

---

**06 / 26** · Service Networking and DNS · [Previous lesson](05-multus.md) · [Course index](../README.md) · [Next lesson](07-services.md)
