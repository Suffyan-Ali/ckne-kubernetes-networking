# Advertise a route to an outside router

A LoadBalancer Service shows an external address. A client on another network still cannot reach it. The address allocator has done one job. The client's router also needs a path to that address.

## Learn the words through one route

Suppose the Service owns `192.0.2.40`. A node tells a lab router that `192.0.2.40/32` is reachable through that node. A /32 is one IPv4 address. A /128 is one IPv6 address. The router can install the route and send packets to the chosen next hop.

**BGP**, the Border Gateway Protocol, exchanges route information. A neighbor is called a peer. An autonomous system number, or ASN, identifies a routing domain. Peers with different ASNs use external BGP. A session uses TCP, normally port 179 on the listening side. The peers exchange routes after agreeing on parameters. A withdrawal removes a previously advertised route.

A router first uses routing policy to select paths for a prefix. When it forwards a packet it uses the longest matching prefix. A /32 match beats a covering /24. If several eligible paths have equal cost, **ECMP** can spread flows among them. A route change can move a flow to a node that lacks its connection state.

## Read the Cilium example in dependency order

[bgp.yaml](../examples/bgp.yaml) uses three resources. Study this in an isolated router lab. Never point the example at a company or internet peer.

1. `CiliumBGPClusterConfig` selects lab edge nodes and defines local ASN 65010 and a peer in ASN 65020. The router must allow the correct peer IP and ASN.
2. `CiliumBGPPeerConfig` chooses IPv4 unicast and matches the label on an advertisement object.
3. `CiliumBGPAdvertisement` selects only Services labelled `ckne-advertise=lab-only` and their assigned LoadBalancer addresses. This is a second, independent selector.
4. The router must accept only the intended lab prefix. Confirm the Service data plane handles the VIP and that a reply can get back. Advertising a prefix does not create a backend or configure all forwarding for it.

## Examine each stage

```bash
kubectl api-resources | grep -i bgp
kubectl get nodes -l ckne-bgp=edge
kubectl get svc -A -l ckne-advertise=lab-only -o wide
kubectl apply --dry-run=server -f examples/bgp.yaml
cilium bgp peers
cilium bgp routes advertised ipv4 unicast
```

On a prepared lab with BGP enabled and a matching lab router, apply the reviewed file without `--dry-run=server`. An Established session proves the peers connected. Check the advertised prefix, the router's received and installed route, the next hop, then a real request from an allowed test client. Look for endpoint locality when `externalTrafficPolicy` is Local.

**Failure drill.** The session is Established with zero prefixes. Check the advertisement selector, the Service selector, the assigned VIP and the address family. If the router receives the prefix but never installs it, inspect its import rules and next-hop reachability. In a controlled lab remove the dedicated advertisement and verify withdrawal before removing the rest of the test resources.

[Control plane configuration](https://docs.cilium.io/en/stable/network/bgp-control-plane/bgp-control-plane-configuration/) · [BGP operations](https://docs.cilium.io/en/stable/network/bgp-control-plane/bgp-control-plane-operation/)

---

**14 / 26** · Advanced Traffic Management · [Previous lesson](13-llm.md) · [Course index](../README.md) · [Next lesson](15-egress.md)
