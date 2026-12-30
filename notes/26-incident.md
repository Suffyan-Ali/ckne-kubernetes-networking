# Connect metrics, traces and logs during an incident

At 10:05 UTC, a chat API starts returning gateway timeouts. The networking team also sees dropped packets. It is tempting to open up the policy immediately. First check whether the drops and the timeouts describe the same requests.

## Work in an order that tests your assumptions

1. **Define impact.** Compare failures to total requests by route, location, version and time. Identify the last good window. Check measurement coverage.
2. **Preserve the request path.** Record one slow request ID, the client, destination, port, protocol and deadline. Find a healthy comparison.
3. **Read the trace.** Did the request reach the handler? Which dependency or queue occupied most of the time? Were retries involved? Check the results against the client deadline.
4. **Read the logs.** Match the exact request to a Gateway, upstream and result. Look at network flows in the same time window and for the correct peers. A timestamp alone is a weak link.
5. **Test one explanation.** Predict an observation that would make the explanation wrong. For a network block, a completed request to the same destination from the same identity weakens a claim of a permanent blanket block.
6. **Mitigate carefully.** Use a reversible change such as returning a small traffic share to known healthy capacity. Define a rollback condition and avoid changing unrelated security rules.
7. **Verify impact again.** Compare the same traffic mix and population. Confirm that the client recovers, queue time improves and expected denials remain in force.

## Choose your next step

```mermaid
flowchart TD
  A["Client reports a timeout"] --> B{"Does the name resolve?"}
  B -->|No| C["Check search path and DNS reachability"]
  B -->|Yes| D{"Did a connection open?"}
  D -->|No| E["Check endpoints, listener, policy and return route"]
  D -->|Yes| F{"Did TLS and routing succeed?"}
  F -->|No| G["Check certificate, host and route conditions"]
  F -->|Yes| H["Follow request spans, queues and dependencies"]
```

This order assumes a new request using DNS and TLS. A reused connection, plaintext endpoint or direct IP changes the checks. If one node alone fails, compare its agent and network state with a working node.

## What belongs in the report?

| Section | Useful example |
|---|---|
| Impact | 20 of 200 chat requests timed out in the sample window |
| Evidence | Matching handler span began before the gateway deadline |
| Uncertainty | We do not yet know why the queue grew |
| Action | Reduce work sent to the saturated pool and preserve the access policy |
| Verification | Compare new TTFT, errors and visitor denials under similar load |

Now open [the evidence case](../practice/case.md). It includes two request timelines and an unrelated policy denial. Try your own diagnosis before reading the answer. The point is to separate what you observed from what you can only infer.

**Last question.** What if a new dashboard shows fewer errors because half the gateways stopped reporting? Check scrape targets, total traffic and an independent client probe. A better graph alone cannot close an incident.

[OpenTelemetry signals](https://opentelemetry.io/docs/concepts/signals/) · [Prometheus querying](https://prometheus.io/docs/prometheus/latest/querying/basics/)

---

**26 / 26** · Observability · [Previous lesson](25-logs.md) · [Course index](../README.md) · [Practice assessment](../practice/mock.md)
