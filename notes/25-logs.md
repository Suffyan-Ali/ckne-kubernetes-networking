# Audit a request using logs and flows

A good audit entry answers who talked to whom, when, how and with what result. Even if two tools both say “allowed,” they may describe different decisions.

| Evidence | Useful fields | What it can establish |
|---|---|---|
| Gateway access log | Time, request ID, host, route, status, upstream, duration and flags | The proxy saw an HTTP request and chose an outcome |
| Network flow record | Source, destination, ports, identity, protocol, verdict and reason | A particular network observation point forwarded or dropped traffic |
| Application log | Operation, caller, result and trace ID | What the handler did |
| Kubernetes audit event | API actor, verb, resource, timestamp and response | Who changed an API object if the event was captured |

Kubernetes API audit logs normally do not contain everyday Pod-to-Pod HTTP requests. A forwarded TCP flow cannot prove HTTP success. An encrypted flow may hide the method and URL from network tools.

## Start with narrow time and workload filters

```bash
kubectl -n ckne get pods -o wide
kubectl -n ckne logs -l app=web --since=10m --timestamps --prefix --tail=40
kubectl -n ckne get events --sort-by=.metadata.creationTimestamp
kubectl -n kube-system logs -l k8s-app=kube-dns --since=10m --tail=30
```

The base BusyBox server has minimal logging. CoreDNS does not necessarily log every query. An empty response may simply mean no matching log was produced.

On a Cilium cluster with Hubble Relay enabled, a configured Cilium CLI and the Hubble client, use `cilium hubble port-forward` in one terminal. In another, run the next commands around the [policy experiment](18-policy.md).

```bash
hubble status
hubble observe --from-pod ckne/visitor --verdict DROPPED --last 15
hubble observe --from-pod ckne/client --namespace ckne --last 15
```

If the client rejects a flag combination, use `hubble observe --help` and keep just the source Pod filter. Inspect timestamps, endpoint identities, destination port and drop reason. Relay visibility, event retention and HTTP visibility depend on configuration.

## Interpret common access log results

A 404 could come from no matching route or from an application. Look for an upstream address. A 503 with no healthy upstream suggests endpoint or health problems. A 504 often means an upstream wait exceeded a deadline. A 403 can come from an authorization filter or the application. In Envoy, flags such as `NR` (no route), `UH` (no healthy upstream) and `UT` (upstream timeout) help narrow the search. Verify the active log format.

**Practice.** For a visitor request, a policy drop at 8080 followed by a client timeout is consistent with a network denial. A reader trace that reaches a handler and returns 403 needs an authorization check instead. Do not mix records from different callers.

**Protect the evidence.** Use UTC timestamps, limit access and retention, and remove tokens, cookies, prompt text and identifying query strings. A sample incident report usually needs just the relevant fields.

[Hubble setup](https://docs.cilium.io/en/stable/observability/hubble/setup/) · [Envoy access logs](https://www.envoyproxy.io/docs/envoy/latest/configuration/observability/access_log/usage) · [API auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/)

---

**25 / 26** · Observability · [Previous lesson](24-tracing.md) · [Course index](../README.md) · [Next lesson](26-incident.md)
