# Limit who can reach a Pod

In our lab, both clients initially reach the web server. We want `client` to keep access, `visitor` to lose it and the reader to reach only DNS and web. Make one change at a time. Use standard Kubernetes NetworkPolicy with an enforcing plugin.

## Read every rule from the selected Pod

The top-level `podSelector` selects the Pods protected by the policy in that policy's namespace. `policyTypes` identifies directions. `Ingress` controls connections coming in. `Egress` controls connections going out. A selected direction becomes isolated. Allowed traffic is the union of the applicable rules for that direction. An empty list of rules allows nothing through that policy. A list containing a completely empty rule allows everything for that direction.

If both ends are isolated, the source needs an egress allow and the destination needs an ingress allow. Return traffic for an allowed connection is implicitly permitted. A later default deny does not cancel an earlier allow. This is different from a firewall rule list where order can decide the outcome.

## Run the three stages

Check the [lab setup](../labs/README.md) first. The optional Gateway is not an allowed reader. Remove these policies before doing Gateway tests. Let changes settle before running each check.

```bash
bash labs/check.sh base
kubectl apply -f labs/policy/01-isolate.yaml
bash labs/check.sh deny
kubectl apply -f labs/policy/02-reader.yaml
bash labs/check.sh allow
kubectl -n kube-system get pods -l k8s-app=kube-dns
kubectl -n ckne exec client -- cat /etc/resolv.conf
kubectl apply -f labs/policy/03-egress.yaml
bash labs/check.sh allow
kubectl -n ckne describe networkpolicy
```

| Stage | Reader to web | Visitor to web | Why |
|---|---|---|---|
| Base | Yes | Yes | No policy in the lab namespace |
| [Isolate](../labs/policy/01-isolate.yaml) | No | No | Both hit isolated web Pods |
| [Allow reader](../labs/policy/02-reader.yaml) | Yes | No | Only role reader gets TCP 8080 |
| [Restrict egress](../labs/policy/03-egress.yaml) | Yes | No | Reader can still reach DNS and the web Pod port |

Check fresh connections. A failure alone could be an unhealthy server. Compare the allowed request and the policy verdict in flow logs. The DNS rule assumes the lab's normal CoreDNS labels and forwarding behavior. NodeLocal DNSCache, host-network DNS or different Service translation timing can require another design.

## Understand AND and OR

Inside one peer entry, combining a namespace selector and a Pod selector means both must match. The DNS rule uses this. Two separate peer entries mean either may match. A Pod selector on its own selects in the policy's namespace. A namespace selector on its own can include every Pod in the matching namespaces. An empty namespace selector matches all namespaces.

For external IP ranges use `ipBlock` with a CIDR and optional `except` entries. Do not rely on it to identify a Pod behind address translation. Standard NetworkPolicy has no portable HTTP path, DNS-name allow rule or ordered explicit deny. Host traffic, non-TCP/UDP/SCTP protocols and treatment of existing connections deserve implementation checks.

**Reset.** Remove just the three policies in this lab directory. Verify that both clients work again.

```bash
kubectl delete -f labs/policy/ --ignore-not-found
bash labs/check.sh base
```

**Challenge.** The reader resolves the Service but cannot open it after an egress change. The policy permits TCP 80 only. In this lab check the actual backend port 8080. Confirm where your implementation enforces the rule.

[NetworkPolicy behavior and examples](https://kubernetes.io/docs/concepts/services-networking/network-policies/)

---

**18 / 26** · Network Security and Policy · [Previous lesson](17-design.md) · [Course index](../README.md) · [Next lesson](19-encryption.md)
