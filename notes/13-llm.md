# Help a model send its first token sooner

A chatbot takes six seconds to start answering. The connection opens in 20 milliseconds. Would a faster network card solve the delay? Measure where the remaining time goes.

## What the model does

A large language model, or LLM, works with small units called tokens. During **prefill** the server processes the prompt. During **decode** it produces new tokens. A **KV cache** stores attention data that can be reused. Routing a repeated prompt prefix to a server with compatible cached data can reduce work. A busy server can still lose that advantage.

**Time to first token** (TTFT) starts at the agreed client boundary and ends at the first generated token. **Inter-token latency** measures gaps between generated tokens. **Throughput** measures how many tokens or requests finish per unit of time. A system can improve total throughput by batching requests while making the first token slower for one user.

## Choose a backend with numbers

Assume two healthy replicas loaded the requested model. Times are made up for practice.

| Component | A, warm cache | B, cold cache |
|---|---:|---:|
| Network and gateway | 30 ms | 30 ms |
| Queue | 650 ms | 50 ms |
| Prefill | 40 ms | 300 ms |
| First decode step | 30 ms | 30 ms |
| Estimated first token | 750 ms | 410 ms |

B wins by 340 ms. If A's queue drops to 100 ms, A takes 200 ms and wins. This model assumes sequential stages. A real server may overlap them. Inspect a trace and compare similar prompt lengths. Never record private prompts to measure them.

## Understand inference-aware routing

```mermaid
flowchart TD
  A["Client request"] --> B["Gateway matches HTTPRoute"]
  B --> C["Select a model pool"]
  C --> D["Ask endpoint picker"]
  E["Queue and cache signals"] --> D
  D --> F["Choose a ready replica"]
  F --> G["Stream tokens to client"]
```

An **InferencePool** groups suitable model server Pods. An **endpoint picker** (EPP) can use queue depth, compatible cached prefixes and available capacity. The gateway routes to the selected replica. This happens after Kubernetes has placed the Pods on nodes. The scheduler chooses where the Pod runs. A request router chooses which running server gets work.

Read [the example](../examples/inference.yaml) on a compatible implementation. The path goes to a pool. The pool selects `model=chat-small` on port 8000 and talks to a separate picker Service on 9002. Check `kubectl api-resources | grep -i inference` and `kubectl explain inferencepool.spec`. Standard HTTPRoute support alone is insufficient.

## Fix the right delay

- If clients receive all tokens together, compare the model's emission times with the gateway. Check response buffering, stream support and idle timeout.
- If the queue grows while connections are fast, inspect batching, token limits and capacity. Admission limits can protect interactive requests from a long backlog.
- If only one replica is slow, compare its queue, cache pressure, model version, device use and route decisions.
- If the picker is unavailable, decide whether the gateway should reject work or select a fallback itself. Review the failure mode and test it in staging.
- When a client cancels, propagate cancellation. Avoid automatically replaying partially delivered streams.

**Practice.** A stream produces 51 tokens with 20 ms between tokens after the first. With B's TTFT the last arrives at about 1,410 ms. There are 50 gaps.

[Inference extension](https://gateway-api-inference-extension.sigs.k8s.io/) · [InferencePool API](https://gateway-api-inference-extension.sigs.k8s.io/api-types/inferencepool/)

---

**13 / 26** · Advanced Traffic Management · [Previous lesson](12-traffic.md) · [Course index](../README.md) · [Next lesson](14-bgp.md)
