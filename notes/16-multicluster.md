# Find a Service across clusters and test failover

Your application runs in east and west. The east backend fails. A client should reach a healthy west backend without a change to its configuration. Three things must work together.

- **Discovery** tells the client or proxy which logical Service to call.
- **Connectivity** carries packets to that cluster and back.
- **Selection** decides whether to prefer local backends, spread load or fail over.

A DNS record only covers part of this design. Plan non-overlapping addresses for directly routed networks, cluster identities, firewall rules, encryption, trust and compatible Service ports before connecting clusters.

## Approach A. Kubernetes Multi-Cluster Services

A **ClusterSet** is a group of clusters connected by an implementation. A **ServiceExport** in the Service namespace asks the implementation to share that name. A controller publishes a **ServiceImport** for consumers and makes backend information available. The typical name is `web.ckne.svc.clusterset.local`. Your implementation determines the path and whether an imported virtual address or endpoint addresses are used.

Use two already connected disposable contexts named `east` and `west`. These commands assume web is running in west and client in east. The [export example](../examples/export.yaml) uses v1alpha1. Check which version your controller serves first.

```bash
kubectl config get-contexts
kubectl --context west api-resources | grep -i serviceexport
kubectl --context west -n ckne get svc web
kubectl --context west apply -f examples/export.yaml
kubectl --context west -n ckne describe serviceexport web
kubectl --context east -n ckne get serviceimport web -o yaml
kubectl --context east -n ckne exec client -- nslookup web.ckne.svc.clusterset.local
kubectl --context east -n ckne exec client -- wget -T 4 -qO- http://web.ckne.svc.clusterset.local/
```

Read the export conditions. A naming or port conflict, missing controller or access restriction can prevent a usable import. Remove the new export with `kubectl --context west delete -f examples/export.yaml` after testing.

## Approach B. Cilium global Services

In a separate, connected Cluster Mesh lab, create compatible Services with the same namespace and name in both clusters. Mark both with `service.cilium.io/global: "true"`. The local Service can then use endpoints shared by the remote cluster. Setting `service.cilium.io/shared: "false"` can stop sharing local backends. Check the exact behavior of the installed release. This design uses Cilium's discovery mechanism and does not require the preceding export exercise.

## Prove recovery, including the slow cases

1. Give each backend a response that identifies its cluster. Record normal latency and the local-to-remote split using fresh requests.
2. In the isolated test environment mark the local backend unready. Measure time until new requests succeed remotely. Watch discovery updates, cached DNS and endpoint health.
3. Check an existing stream separately. Reconnecting is different from moving a live socket. Test whether the remote side has enough capacity.
4. Restore local readiness and confirm the intended traffic preference returns. Check remote costs and consistency of any data written during failover.

**Question.** The imported name resolves but the remote request times out. What next? Check the imported endpoints, remote readiness, route or inter-cluster gateway, policy, return path and MTU. A workload using mTLS also needs to trust the remote identity.

[Multi-Cluster Services](https://multicluster.sigs.k8s.io/concepts/multicluster-services-api/) · [ServiceExport](https://multicluster.sigs.k8s.io/api-types/service-export/) · [Cilium global Services](https://docs.cilium.io/en/stable/network/clustermesh/global-services/)

---

**16 / 26** · Advanced Traffic Management · [Previous lesson](15-egress.md) · [Course index](../README.md) · [Next lesson](17-design.md)
