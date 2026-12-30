# Use Prometheus to measure network health

A **counter** increases as events happen and may reset when a process restarts. A **gauge** can rise or fall, like current ready endpoints. A **histogram** counts observations in buckets. It can estimate how many requests are slow.

## Read a useful dashboard

Start with request rate, errors and duration. Add saturation signals such as queued requests, exhausted connection tracking space or packet drops. Group by an actionable dimension, such as route, node or zone. Compare the same time range with a known healthy period. Check `up` and scrape times before interpreting a blank graph as zero.

For the following PromQL examples, use a Prometheus server scraping the CoreDNS metrics plugin. Check which metric names and labels exist. These queries assume one cluster and a classic histogram.

### How many DNS replies of each kind per second?

```promql
sum by (rcode) (rate(coredns_dns_responses_total[5m]))
```

`rate` turns a counter into an average per second over the window and handles common resets. Apply it before adding the different series. NXDOMAIN can be a normal result of search suffixes. SERVFAIL deserves separate investigation.

### What percentage of replies are SERVFAIL?

```promql
100 * sum(rate(coredns_dns_responses_total{rcode="SERVFAIL"}[5m]))
  / sum(rate(coredns_dns_responses_total[5m]))
```

If 18 of 900 replies have server failure, the ratio is 2%. A missing series can give an empty result. A zero denominator makes a ratio undefined. Confirm a meaningful request volume and metric availability before alerting. A dropped query may never reach CoreDNS, so a good response ratio does not guarantee client success.

### How slow is the slow end of the distribution?

```promql
histogram_quantile(
  0.95,
  sum by (le) (rate(coredns_dns_request_duration_seconds_bucket[5m]))
)
```

`le` means less than or equal to a bucket boundary. Keep it when grouping classic buckets. A result near 0.080 seconds suggests about 95% of measured requests finished within roughly 80 ms. Bucket sizes affect accuracy. Averages can hide slow requests. Do not average p95 values across Pods to get a cluster p95.

## Inspect one instance without Prometheus

If CoreDNS exposes metrics on 9153, run `kubectl -n kube-system port-forward deployment/coredns 19153:9153`. In another terminal run `curl -fsS http://127.0.0.1:19153/metrics | grep '^coredns_dns_' | head`. Stop forwarding when done. This is one replica's snapshot. Queries may go to another replica.

## Calculate a basic reliability target

A service level indicator (SLI) is a measured result. A service level objective (SLO) is its target. If at least 99.9% of 100,000 eligible calls must succeed, at most 100 failures fit. With 73 already used, 27 remain in this fixed example. Define which requests qualify and what counts as a failure.

**Check yourself.** Errors increase from 10 to 20 per minute but traffic increases from 100 to 1,000. The error percentage drops from 10% to 2%. Show both the count and the rate.

[Prometheus functions](https://prometheus.io/docs/prometheus/latest/querying/functions/) · [CoreDNS metrics](https://coredns.io/plugins/metrics/)

---

**23 / 26** · Observability · [Previous lesson](22-signals.md) · [Course index](../README.md) · [Next lesson](24-tracing.md)
