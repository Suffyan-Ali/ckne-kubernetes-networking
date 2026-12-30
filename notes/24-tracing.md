# Trace one slow request from client to server

A **trace** groups the work done for one request. A **span** is one timed operation in that trace. It has a span ID, a trace ID, start and end times, and often a parent ID. The parent relationship explains which work caused other work to start.

## How a request stays connected

An instrumented client creates a span and passes context in headers such as `traceparent`. The receiving service extracts it, creates its own span and passes the context to the next dependency. OpenTelemetry libraries generate data. An optional Collector receives, processes and exports it. A tracing system such as Jaeger stores or queries it for the operator.

A proxy can record its own work. It cannot automatically see the internal queue of an uninstrumented application. HTTP propagation requires the application or suitable middleware to carry context into its outgoing calls. Treat externally supplied metadata carefully. Never put credentials or prompt text in attributes or baggage.

## Read a timeline without adding overlapping times

Suppose the following times are milliseconds from the start of one request.

| Span | Start | End | Duration |
|---|---:|---:|---:|
| Client | 0 | 900 | 900 |
| Gateway | 25 | 875 | 850 |
| API handler | 55 | 850 | 795 |
| Database | 90 | 790 | 700 |
| Permissions check | 90 | 170 | 80 |

The database and permissions check start together. If the handler waits for both, the database finishes last. Adding 900, 850 and 795 double-counts the same time. The **critical path** is the chain of operations that determines when the request can finish. Improving an already short parallel branch may have little effect.

The 50 ms outside the Gateway is an observation. It may include client preparation, connection, network and response reading. Gaps between services can also reflect queueing, missing spans and clocks that disagree. Confirm the cause before calling a gap network latency.

## Investigate in Jaeger

1. Select the correct service, operation, environment and incident window. If you already have a trace ID, search for it directly.
2. Compare a failed or slow trace with a healthy one on the same route. Expand child operations. Look for repeated client calls, timeout boundaries, errors and unexpected region changes.
3. Read resource attributes such as workload, version and namespace. Check that both traces used comparable request sizes.
4. Match the slow hop to access logs or flow records by time and peer. A retry can produce several backend attempts for one user request.
5. Repeat with a fresh trace after one change. Verify the improvement also appears in metrics across many requests.

Head sampling chooses early, before the result is known. Tail sampling can retain interesting outcomes after seeing spans but costs memory and coordination. A missing trace may reflect sampling, exporter failure or lost context.

**Practice.** If the database drops from 700 to 300 ms and all sequential overhead stays fixed, the example could fall from 900 to about 500 ms. It still waits longer for that branch than for the 80 ms check. Compare this with [the lab incident](../practice/case.md).

[OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/) · [Jaeger architecture](https://www.jaegertracing.io/docs/latest/architecture/)

---

**24 / 26** · Observability · [Previous lesson](23-metrics.md) · [Course index](../README.md) · [Next lesson](25-logs.md)
