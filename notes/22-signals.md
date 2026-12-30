# Choose the right evidence for a network problem

A dashboard turns red. Someone says the network is slow. Before opening a terminal, ask which users, routes and times are affected. A dashboard can tell you the size of a problem. Another source may tell you the reason.

| Signal | What it records | Useful question | Common limitation |
|---|---|---|---|
| Metrics | Numbers over time | How many calls failed in each zone? | Aggregation hides individual calls |
| Traces | Timed steps for a request | Which operation consumed the time? | Sampling and missing instrumentation leave gaps |
| Logs | Specific events and fields | Which identity was denied and why? | Events may be missing or have inconsistent fields |

A network flow record is a structured event about communication. It can show addresses, workload labels, ports and a decision. A packet capture shows a lower-level view at one point. A Kubernetes Event can show sandbox or readiness failure. Each answers a different question.

## Instrument a single request path

1. At the client, measure lookup, connection, TLS, first response and total time. A user can wait before the Gateway sees any request.
2. At the Gateway, record route, upstream target, status, timing and a request identifier. Count traffic, errors and duration by route.
3. At the Service and node, observe ready endpoints, forwarding state, dropped flows, retransmissions and resource pressure.
4. At the server, record a trace span for the handler and each important dependency. Include queue time where possible.
5. Connect the records with time, workload, version, route and a request or trace ID where available. Keep high-cardinality values such as request IDs out of metric labels.

## Measure a local request

After [the Gateway lab](10-gateway.md), start its port-forward and run this in another terminal.

```bash
curl --noproxy '*' -sS -o /dev/null -H 'Host: web.ckne.test' \
  -w 'connect=%{time_connect} first_byte=%{time_starttransfer} total=%{time_total} code=%{http_code}\n' \
  http://127.0.0.1:8888/
```

The values are cumulative seconds from curl's start. If connect is 0.015, first byte 0.180 and total 0.200, then about 165 ms passed from connection to first byte and 20 ms from first byte to completion. The 165 ms includes several possible causes. The forward itself adds overhead, and connecting to an IP skips public DNS.

**Exercise.** A client sees a five-second timeout but the Gateway has no matching access log. Check whether logs are complete, then investigate name resolution, connect, TLS and the selected address. A missing log alone cannot prove a packet never arrived.

[OpenTelemetry signals](https://opentelemetry.io/docs/concepts/signals/) · [Hubble observability](https://docs.cilium.io/en/stable/observability/hubble/setup/)

---

**22 / 26** · Observability · [Previous lesson](21-identity.md) · [Course index](../README.md) · [Next lesson](23-metrics.md)
