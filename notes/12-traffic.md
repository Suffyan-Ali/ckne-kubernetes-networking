# Pick the right place to manage traffic

A user outside the cluster opens a dashboard. The dashboard calls a model server. That server sends usage data to another network. These are three different conversations. Give each its own source, destination and success check.

| Direction | Meaning | Possible control |
|---|---|---|
| Ingress | Traffic enters a boundary | Load balancer, Gateway, HTTPRoute |
| East-west | Workloads talk to each other | Service, mesh, NetworkPolicy |
| Egress | A workload leaves a boundary | Policy, egress gateway, external firewall |
| Cross-cluster | The target belongs to another cluster | Shared discovery and a routed or gateway path |

The word ingress also appears in NetworkPolicy, where it means incoming traffic to selected Pods. The Kubernetes **Ingress** resource is a specific HTTP routing API. Identify which meaning applies before changing anything.

## Match the layer to the decision

1. **Layer 3** chooses an IP route. A router can learn which cluster can reach an address.
2. **Layer 4** chooses a destination for a transport flow. It can handle non-HTTP applications and encrypted traffic without inspecting a URL.
3. **Layer 7** reads the application protocol. A proxy can match a hostname, path, method or header. To read encrypted HTTP it normally needs to terminate TLS.
4. A **service mesh** can apply workload identity, security and traffic behavior between applications. The control plane distributes configuration. A proxy such as Envoy handles real requests. Deployments may place proxies beside workloads, at gateways or elsewhere.

## Release a change safely

Imagine `web-stable` and `web-canary` are two distinct Services. Start with an explicit request header for your test team. Then assign weights 95 and 5 in one HTTPRoute rule. Observe many independent requests. If 2,000 arrive, around 100 may hit the canary. Exactly 100 is not guaranteed. Check errors and latency **per version**. Restore the previous weights if the new version is worse.

A mirror sends an extra copy of a request to another backend while normally ignoring its reply. A mirrored payment could still cause a real charge. Use safe read-only traffic with sensitive information removed. A redirect tells the client to make another request. A rewrite changes what the upstream sees.

## Bound the work

A timeout limits waiting. A retry repeats an operation. A circuit breaker limits work against a failing dependency. Rate limiting protects capacity. Support for these features varies across implementations. Use only fields supported by the installed controller.

Suppose the total client budget is 2 seconds. Reserve 300 ms for overhead. Two 700 ms attempts with 100 ms between them fit in the remaining 1,700 ms. Three such attempts do not fit. Retry only safe operations or use an application-level idempotency mechanism. Three layers each making up to three attempts can turn one call into 27 backend attempts.

**Exercise.** One gRPC connection carries 100 calls and all go to one backend. Compare one connection per caller with a protocol-aware proxy. Decide whether your target is balanced connections, requests or actual work. Check timeouts and cancellation before changing replicas.

[Gateway API guides](https://gateway-api.sigs.k8s.io/guides/) · [Envoy overview](https://www.envoyproxy.io/docs/envoy/latest/intro/what_is_envoy)

---

**12 / 26** · Advanced Traffic Management · [Previous lesson](11-service-failure.md) · [Course index](../README.md) · [Next lesson](13-llm.md)
