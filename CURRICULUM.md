# Curriculum and evidence map

**Reviewed 30 December 2026.** The CNCF overview gives the domain weights. The Linux Foundation publishes both the exam competencies and the detailed pathway outline. This map paraphrases the public objectives. The 26 lessons follow the five pathway courses, including their introductory concepts. The course identifiers below are references to the public outline. The examples and assessment here are independent study material.

The exam is hands-on and lasts 120 minutes. CKA-level administration skills are useful. Check the current exam instructions before booking. The software versions and 16-task practice format in this repository are study choices.

## 1. Core Infrastructure and CNI · 15% · LFS2015

| Skill | Lessons | Proof of understanding |
|---|---|---|
| 01 · Install a network plugin and check node readiness | [01](notes/01-pod-network.md), [02](notes/02-cni.md) | Compare node and agent state before and after installation |
| 02 · Plan Pod CIDRs and diagnose address allocation | [03](notes/03-ipam.md) | Split a /22 into /26 blocks and check the allocator |
| 03 · Use Linux tools to trace a packet | [04](notes/04-linux.md), [06](notes/06-dataplane.md) | Identify the route, NAT state and TCP handshake |
| 04 · Isolate Pod connectivity and name lookup failures | [01](notes/01-pod-network.md), [04](notes/04-linux.md), [09](notes/09-dns.md), [11](notes/11-service-failure.md) | Compare a direct address with a full name from the same client |
| 05 · Attach another network to one Pod | [05](notes/05-multus.md) | Inspect net1, allocation and the default route |

## 2. Service Networking and DNS · 25% · LFS2016

| Skill | Lessons | Proof of understanding |
|---|---|---|
| 06 · Expose a transport port using a Service | [07](notes/07-services.md) | Map 80 to 8080 and inspect a NodePort |
| 07 · Explain kube-proxy and alternative forwarding paths | [06](notes/06-dataplane.md) | Identify which agent owns Service forwarding |
| 08 · Change cluster name resolution using CoreDNS | [09](notes/09-dns.md) | Add a test zone and preserve the ordinary cluster lookup |
| 09 · Trace a failed Service through its layers | [11](notes/11-service-failure.md) | Correct a mismatched selector and prove recovery |
| 10 · Manage backend availability | [08](notes/08-endpoints.md) | Change readiness and inspect all relevant slices |
| 11 · Connect a Gateway listener to an HTTP route | [10](notes/10-gateway.md) | Verify a matching host and a rejected host |

## 3. Advanced Traffic Management · 20% · LFS2017

| Skill | Lessons | Proof of understanding |
|---|---|---|
| 12 · Choose a model endpoint for lower latency | [12](notes/12-traffic.md), [13](notes/13-llm.md) | Compare queue time with cached prompt savings |
| 13 · Expose an address through network routing | [14](notes/14-bgp.md) | Verify a selected BGP prefix at the peer and client |
| 14 · Send selected outbound traffic through a gateway | [15](notes/15-egress.md) | Predict the observed source for two different clients |
| 15 · Discover and balance Services in more than one cluster | [16](notes/16-multicluster.md) | Check import, remote response and local recovery |

## 4. Network Security and Policy · 25% · LFS2018

| Skill | Lessons | Proof of understanding |
|---|---|---|
| 16 · Limit incoming and outgoing Pod traffic | [17](notes/17-design.md), [18](notes/18-policy.md) | Run a reader and visitor test with DNS preserved |
| 17 · Identify and verify network encryption boundaries | [19](notes/19-encryption.md) | Compare local and cross-node traffic |
| 18 · Manage a certificate at a Gateway | [20](notes/20-tls.md) | Prove the DNS identity, trust and renewal path |
| 19 · Authenticate and authorize a workload | [21](notes/21-identity.md) | Distinguish identity failure from a denied method |

## 5. Observability · 15% · LFS2019

| Skill | Lessons | Proof of understanding |
|---|---|---|
| 20 · Measure network health with time series | [22](notes/22-signals.md), [23](notes/23-metrics.md) | Calculate a failure ratio and interpret p95 |
| 21 · Locate the slow step in an end-to-end trace | [24](notes/24-tracing.md), [26](notes/26-incident.md) | Separate nested times from a real wait |
| 22 · Audit a request using event records | [25](notes/25-logs.md), [26](notes/26-incident.md) | Connect an access event to the correct workload and decision |

## Sources and scope

- [CNCF certification overview and domain weights](https://www.cncf.io/training/certification/ckne/)
- [CNCF curriculum repository and published PDF](https://github.com/cncf/curriculum/blob/main/CKNE_Curriculum.pdf)
- [Linux Foundation exam competencies](https://training.linuxfoundation.org/certification/certified-kubernetes-network-engineer-ckne/)
- [Linux Foundation pathway and course outlines](https://training.linuxfoundation.org/certification/ckne-certification-pathway/)
- [Exam instructions and example tools](https://docs.linuxfoundation.org/tc-docs/certification/important-instructions-ckne)
- [Exam resource policy](https://docs.linuxfoundation.org/tc-docs/certification/certification-resources-allowed)

CNCF publishes its [curriculum](https://github.com/cncf/curriculum) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Domain labels and percentages are attributed to CNCF. The order, wording of the study goals, examples and practice activities are adapted for independent learning. Individual lessons link to the respective upstream implementation guides. No affiliation with or endorsement by CNCF or the Linux Foundation is implied.

[Return to the lessons](README.md)
