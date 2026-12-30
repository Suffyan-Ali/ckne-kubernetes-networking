# Plan IP ranges and find exhausted pools

**IPAM** means IP address management. It decides which address is available, records who uses it and releases it later. The first question in an address problem is who owns the pool.

## Separate the address types

| Type | Example | Who uses it |
|---|---|---|
| Node subnet | 172.18.0.0/16 | Machines that host Pods |
| Pod pool | 10.244.0.0/16 | Workload interfaces |
| One node block | 10.244.2.0/24 | A subset of the Pod pool |
| Service pool | 10.96.0.0/12 | Virtual front doors for Services |
| External VIP | 192.0.2.40 | A lab load balancer address |

These are examples. A NodePort is a port number, not another IP range. Compare planned networks with the physical LAN, cloud VPC, Docker networks, VPN and any other cluster you will connect.

## Work it out by hand

An IPv4 address has 32 bits. A CIDR prefix says how many are fixed. A /24 leaves eight bits, so it contains 2 to the power of 8, or 256 addresses. A /26 leaves six, giving 64. Splitting one /24 into /26 blocks gives four starting points, at .0, .64, .128 and .192. A longer prefix means a smaller block.

A /16 split into /24 blocks gives 256 blocks. For 100 nodes, one /24 each leaves 156 blocks before other reservations. A Pod on one full node may still fail when other nodes have free addresses. The usable count depends on reservations, IPAM mode, node limits and cloud interface limits. Include rollout surge, system Pods, failed releases and growth.

```bash
python3 - <<'PY'
import ipaddress
pool = ipaddress.ip_network('10.244.2.0/24')
for block in pool.subnets(new_prefix=26):
    print(block, block.num_addresses)
print(pool.overlaps(ipaddress.ip_network('10.244.2.128/25')))
PY
kubectl get nodes -o custom-columns='NODE:.metadata.name,RANGES:.spec.podCIDRs'
kubectl get pods -A -o wide
kubectl get svc -A
```

## Find the allocator

In the lab the control plane assigns Pod CIDRs to nodes and Cilium uses them. In Cilium cluster-pool mode its operator assigns blocks through CiliumNode objects. Check `kubectl get ciliumnodes -o yaml` when that mode is in use. A cloud-native plugin may attach real subnet addresses to an interface. A host-local allocator records allocations on each node independently.

If a Pod reports no free addresses, compare its node with a healthy one. Count allocated addresses, inspect allocator logs and check for stale records, subnet limits and free blocks. Fix the actual shortage. Adding a node helps only if it can get another block. Follow the plugin's documented expansion process. Never delete live leases to make space.

**Dual stack.** A Pod can have IPv4 and IPv6 addresses. Read `status.podIPs` and the Service's `ipFamilies`, `ipFamilyPolicy` and `clusterIPs`. Check A and AAAA records and routes for each family. One family can work while the other fails. A /64 IPv6 subnet has 64 address bits after the prefix. IPv4 capacity shortcuts do not apply.

**Practice.** Twelve nodes need a separate /26 each. A /23 gives eight blocks. A /22 gives sixteen and leaves four free.

[Cluster-pool IPAM](https://docs.cilium.io/en/stable/network/concepts/ipam/cluster-pool/) · [Dual-stack Services](https://kubernetes.io/docs/concepts/services-networking/dual-stack/)

---

**03 / 26** · Core Infrastructure and CNI · [Previous lesson](02-cni.md) · [Course index](../README.md) · [Next lesson](04-linux.md)
