# Make outgoing traffic use a known address

A partner accepts requests from one IP. Your Pods move between nodes, so their apparent source address changes. An egress gateway gives selected traffic a controlled way to leave the cluster.

## Identify the five decisions

1. **Who sends?** Select Pods by namespace and identity labels. In [egress.yaml](../examples/egress.yaml) only readers in `ckne` qualify.
2. **Where to?** The example uses `203.0.113.32/28`, covering .32 through .47. A destination of .48 falls outside the range. Use narrow destination ranges. Some systems also support exclusions.
3. **Which exit?** A node label identifies a dedicated gateway. Confirm its actual interface and route to the partner.
4. **What address?** The exit changes the source address using SNAT. The configured address must belong to the gateway's network environment. A policy cannot reserve a cloud IP by itself.
5. **How does the reply return?** The response must get back to the place that remembers the translation. The gateway restores the original destination and routes the response to the Pod.

If the exit uses a private address, a cloud NAT device may change it again. The partner must allow the address seen **at the partner**. Check an approved test server's access logs.

## Use a prepared Cilium environment

The base lab intentionally keeps kube-proxy. Cilium's egress gateway requires its kube-proxy replacement, BPF masquerading and the egress gateway feature. Check the installed release for restrictions including identity mode and Cluster Mesh. Use an isolated configuration instead of switching the base cluster mid-exercise.

```bash
helm get values cilium -n kube-system
kubectl get node -l ckne-exit=partner -o wide
kubectl -n ckne get pods --show-labels
kubectl apply --dry-run=server -f examples/egress.yaml
kubectl get ciliumegressgatewaypolicies
kubectl -n kube-system exec ds/cilium -c cilium-agent -- cilium-dbg bpf egress list
```

A server dry run checks admission. To test behavior, adapt the example to your owned lab server and allocated address, apply it in that prepared environment, wait for the agent to program it and inspect the source node's agent. Use fresh connections.

| Test | Expected result |
|---|---|
| Reader calls included address | Partner observes the planned exit address or its last NAT |
| Visitor calls the same address | This particular gateway rule does not select the visitor |
| Reader calls excluded destination | This particular rule does not redirect it |
| Exit node becomes unavailable | Observe loss or failover according to the design, then retest new connections |

Policies may take time to apply to new Pods. An external firewall can reject traffic from any unapproved source during that gap. Egress routing by itself does not deny other routes. Use an egress allowlist when the security goal is to limit destinations.

**Reset.** Delete only the reviewed test policy you created. Verify that the approved server sees the former source again. Never assume changing gateway nodes preserves active TCP connections.

[Cilium egress gateway requirements and checks](https://docs.cilium.io/en/stable/network/egress-gateway/egress-gateway/)

---

**15 / 26** · Advanced Traffic Management · [Previous lesson](14-bgp.md) · [Course index](../README.md) · [Next lesson](16-multicluster.md)
