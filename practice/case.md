# Offline investigation · A timeout and a policy drop

All data is synthetic. You need no cluster, GPU, internet connection or additional Python packages. The clock is UTC. Each metrics row covers a five-minute window. Both gateways reported in every window.

## Your assignment

At 10:05 the chat error rate increases. A colleague notices a dropped flow and suggests removing the web isolation policy. You have ten minutes to decide whether the evidence supports that change.

```bash
python3 practice/inspect_case.py
```

Or read the [windows](windows.csv), [trace spans](spans.csv) and [events](events.jsonl) directly. The trace times start at each request's own zero. The example backend keeps working after the Gateway stops waiting.

1. Calculate timeout percentages for the three chat windows. Compare health checks separately.
2. For r41 and r42, calculate queue time and prefill time. Which changed most?
3. Did r42 start executing in the handler? Did its first token finish before the proxy deadline?
4. Compare the denied caller, destination and port with the failing access record.
5. Propose one reversible mitigation, one extra measurement and a test that a security rule still works.

## Evidence at a glance

| UTC | Chat timeouts | Health timeouts |
|---|---:|---:|
| 09:55 | 1 / 200 | 0 / 100 |
| 10:05 | 20 / 200 | 0 / 100 |
| 10:15 | 2 / 200 | 0 / 100 |

| Trace | Gateway | Handler | Queue | Prefill | First token |
|---|---|---|---|---|---|
| r41 | 0–490 | 20–470 | 25–90 | 90–420 | 420–455 |
| r42 | 0–2000 | 22–2420 | 26–2046 | 2046–2376 | 2376–2411 |

At 10:05:04 a visitor was denied access to web on 8080. At 10:05:05 reader traffic was forwarded to model-b on 8000. At 10:05:07 the Gateway logged r42 from the reader to model-b with HTTP 504, flag UT and a 2,000 ms duration. The application recorded completion after the deadline.

Write your incident note before opening [the worked solution](case-solution.md).
