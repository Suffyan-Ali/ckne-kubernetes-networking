# Two-hour practice assessment

These 16 original tasks are practice material. They make no prediction about exam questions. Use the [base lab](../labs/README.md), the [advanced examples](../examples/README.md) and [offline case](case.md). Set up any optional controllers before starting the timer. When a controller is unavailable, write the configuration and expected observations. Record those tasks as design practice, separate from verified live work.

Spend 110 minutes on tasks and keep 10 for review. The point weights follow the public domain percentages. Score yourself only when you can show the requested result and explain why. Restore the initial state after each change.

| # | Min | Pts | Task and evidence |
|---|---:|---:|---|
| 1 | 5 | 4 | Identify the primary plugin, its agents and the Pod ranges. Explain why the fresh kind nodes initially showed NotReady. |
| 2 | 4 | 4 | Divide 10.55.0.0/22 into /26 blocks. Give the last block and decide whether 14 nodes fit with one block each. |
| 3 | 7 | 4 | From one client reach two direct web Pod IPs. Show which test crosses nodes. Explain what a SYN with no observed reply proves. |
| 4 | 5 | 3 | Design a second storage interface named net1. Specify how to avoid duplicate IPs and preserve the cluster route. |
| 5 | 7 | 6 | Create another Service on 9080 for the same Pods. Prove that the listener remains 8080. Remove the new Service. |
| 6 | 7 | 6 | Make one web Pod unready without stopping its process. Identify the affected EndpointSlice item, then recover it. |
| 7 | 7 | 6 | Compare regular and headless lookup results. Explain a CoreDNS change limited to lab.test. |
| 8 | 8 | 7 | Route web.ckne.test through the Gateway. Show a successful request, an unmatched host and the two most relevant route conditions. |
| 9 | 6 | 6 | For equal overhead compare a 400 ms queue and 80 ms prefill with a 40 ms queue and 260 ms prefill. Explain the choice and identify an inference-aware routing mechanism. |
| 10 | 7 | 5 | Explain why an established BGP peer might advertise no VIPs. Show the selector chain and two independent checks after repair. |
| 11 | 8 | 5 | Plan a fixed egress IP for readers calling one partner subnet. Include a negative control and a test at the partner. |
| 12 | 6 | 4 | Export a west Service to east. State how to distinguish discovery failure from reachability failure and test recovery. |
| 13 | 10 | 10 | Allow only reader-to-web ingress. Constrain reader egress to web and lab DNS. Show working and denied calls and restore the baseline. |
| 14 | 9 | 8 | Configure a lab TLS listener and verify the hostname without disabling trust. Describe the backend protection boundary and one cross-node encryption test. |
| 15 | 8 | 7 | Require a verified reader principal and GET only. Explain the evidence for a handshake failure versus an HTTP denial. |
| 16 | 6 | 15 | Use the offline evidence. Calculate the peak error rate and queue time, judge the drop, recommend one mitigation and name two checks. |

Use a blank page to record **context**, **command or manifest**, **result**, **reason** and **reset**. Then check the [worked answers](answers.md). Revisit any answer you guessed, even if it was correct.
