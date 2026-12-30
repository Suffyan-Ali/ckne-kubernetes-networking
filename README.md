# Certified Kubernetes Network Engineer · Study notes

**Suffyan Ali** · [GitHub](https://github.com/Suffyan-Ali) · [LinkedIn](https://www.linkedin.com/in/suffyanali)

Why does a Service name resolve when no Pod can answer? Where does a chatbot spend two seconds before sending its first token? Follow a request from the Linux network interface to the application and use evidence to locate the failure.

**26 lessons · 22 public exam competencies · 5 domains · 16 practice tasks**

[Start with one request](START-HERE.md) · [Build the Ubuntu lab](labs/README.md) · [Check syllabus coverage](CURRICULUM.md) · [Investigate a timeout offline](practice/case.md)

## Choose your starting point

- **New to Kubernetes networking?** Read the [short introduction](START-HERE.md) and follow lessons 1–5 in order.
- **Comfortable with kubectl?** Set up the [two-worker lab](labs/README.md). Break a selector in [lesson 11](notes/11-service-failure.md), repair it and prove both clients work again.
- **Preparing for an assessment?** Try the [two-hour practice set](practice/mock.md), use the [worked answers](practice/answers.md) and revisit the [quick reference](REVISION.md).
- **No cluster available?** Run `python3 practice/inspect_case.py` from this folder. The data is synthetic and the script needs no external packages.

## Course index

| Module | Weight | Lessons | What you will be able to do |
|---|---:|---|---|
| Core Infrastructure and CNI | 15% | [01–05](notes/01-pod-network.md) | Follow packets, allocate addresses and diagnose Pod failures |
| Service Networking and DNS | 25% | [06–11](notes/06-dataplane.md) | Expose a workload, check discovery and repair routing |
| Advanced Traffic Management | 20% | [12–16](notes/12-traffic.md) | Choose an exit, advertise a route and improve inference traffic |
| Network Security and Policy | 25% | [17–21](notes/17-design.md) | Restrict a connection and verify both encryption and identity |
| Observability | 15% | [22–26](notes/22-signals.md) | Match metrics, traces and logs to one incident |

### 1. Core Infrastructure and CNI

- [01 · How one Pod reaches another](notes/01-pod-network.md)
- [02 · What creates a Pod network](notes/02-cni.md)
- [03 · Plan IP ranges and find exhausted pools](notes/03-ipam.md)
- [04 · Troubleshoot a connection with Linux tools](notes/04-linux.md)
- [05 · Give one Pod two network interfaces](notes/05-multus.md)

### 2. Service Networking and DNS

- [06 · How a Service IP reaches a real server](notes/06-dataplane.md)
- [07 · Choose a Service and get the ports right](notes/07-services.md)
- [08 · Decide when an endpoint should receive traffic](notes/08-endpoints.md)
- [09 · Resolve Service names and customize CoreDNS](notes/09-dns.md)
- [10 · Route an HTTP request through Gateway API](notes/10-gateway.md)
- [11 · Investigate a Service that stopped working](notes/11-service-failure.md)

### 3. Advanced Traffic Management

- [12 · Pick the right place to manage traffic](notes/12-traffic.md)
- [13 · Help a model send its first token sooner](notes/13-llm.md)
- [14 · Advertise a route to an outside router](notes/14-bgp.md)
- [15 · Make outgoing traffic use a known address](notes/15-egress.md)
- [16 · Find a Service across clusters and test failover](notes/16-multicluster.md)

### 4. Network Security and Policy

- [17 · Design a network around allowed conversations](notes/17-design.md)
- [18 · Limit who can reach a Pod](notes/18-policy.md)
- [19 · Find exactly where traffic is encrypted](notes/19-encryption.md)
- [20 · Serve a verified HTTPS hostname](notes/20-tls.md)
- [21 · Prove which workload is calling](notes/21-identity.md)

### 5. Observability

- [22 · Choose the right evidence for a network problem](notes/22-signals.md)
- [23 · Use Prometheus to measure network health](notes/23-metrics.md)
- [24 · Trace one slow request from client to server](notes/24-tracing.md)
- [25 · Audit a request using logs and flows](notes/25-logs.md)
- [26 · Connect metrics, traces and logs during an incident](notes/26-incident.md)

## Suggested four-week plan

| Week | Read | Evidence to produce |
|---|---|---|
| 1 | Lessons 1–5 | Sketch a local and remote packet path. Calculate an address plan. |
| 2 | Lessons 6–11 | Compare direct IP, Service IP and DNS. Recover from a bad selector and an unready Pod. |
| 3 | Lessons 12–18 | Explain a slow first token. Design an advertised VIP and a controlled exit. Prove an allowed and a denied request. |
| 4 | Lessons 19–26 | Validate HTTPS, explain workload identity, solve the evidence case and attempt the timed tasks. |

## Lab boundaries

The [Ubuntu instructions](labs/README.md) create a dedicated kind cluster with Cilium and kube-proxy. Run one experiment at a time. [Additional examples](examples/README.md) explain which controllers, devices and extra clusters are required. Do not apply the whole repository. The notes combine portable Kubernetes concepts and clearly identified implementation examples.

The [study map](CURRICULUM.md) ties the published Linux Foundation pathway and official CNCF exam weights to each lesson. These independent notes use original explanations and practice scenarios. They do not reproduce private training materials or live exam questions. The public outline was checked on 30 December 2026.

[Official CNCF overview](https://www.cncf.io/training/certification/ckne/) · [Public pathway](https://training.linuxfoundation.org/certification/ckne-certification-pathway/) · [Validation guide](checks/README.md)
