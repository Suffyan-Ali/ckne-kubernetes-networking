# Find exactly where traffic is encrypted

Imagine a browser sends an HTTPS request. A gateway decrypts it, reads the path and makes a plain HTTP request to a Pod on another node. The browser lock covers the first leg. You must inspect the second leg separately.

## Choose the endpoints of protection

| Method | Typical protected path | What still needs attention |
|---|---|---|
| WireGuard or IPsec between nodes | Selected traffic crossing the physical network | Same-node traffic, host exclusions and trust on either node |
| TLS at a Gateway | Client to Gateway | Gateway to backend leg |
| Mutual TLS between workload proxies | One authenticated proxy to another | Local connection from app to proxy and authorization rules |
| TLS inside the applications | Client library to server process | Certificate validation, rotation, application access |

WireGuard is a tunnel protocol. IPsec is a set of IP protection protocols. Both need working peers, compatible settings and a path large enough for the extra headers. A private virtual network or VXLAN overlay by itself does not guarantee confidentiality. Encryption of Kubernetes Secrets in storage protects a different path.

## Optional lab. Compare two nodes

Use a **new** disposable cluster at the network installation step of [the setup](../labs/README.md). Confirm both nodes have kernel support for WireGuard. In the Helm install command add `--set encryption.enabled=true --set encryption.type=wireguard`. Do not run a second install over an existing release. Finish the setup and deploy the same test Pods.

Cilium's default transparent WireGuard protection covers eligible traffic between Cilium-managed endpoints on different nodes. Same-node packets normally stay outside that tunnel. Host-to-host protection is a separate feature, `encryption.nodeEncryption`, with version-specific limitations. Verify coverage for control-plane nodes and host-network workloads explicitly.

```bash
kubectl -n ckne get pods -o wide
kubectl -n kube-system get pods -l k8s-app=cilium -o wide
kubectl -n kube-system exec ds/cilium -c cilium-agent -- cilium-dbg status
kubectl -n kube-system exec ds/cilium -c cilium-agent -- cilium-dbg encrypt status
bash labs/check.sh base
```

A DaemonSet exec selects one Pod. For a specific node use the matching agent Pod name. Check the encryption mode, expected peers and counters on both nodes. During a direct cross-node request, inspect only the lab's outer interface for tunnel traffic. For Cilium WireGuard this normally means UDP 51871. Expect a different view at a Pod interface after decryption. One example capture filter is `udp port 51871`, using the bounded method from [the Linux lesson](04-linux.md).

## When it fails

If all remote traffic fails after enabling encryption, compare tunnel peers, allowed UDP, address routes and agent logs. If only large requests fail, check inner MTU and path MTU discovery. If a same-node test shows plain HTTP, compare it with the stated protection boundary. Use workload TLS if the application requires that path to be encrypted too.

**Evidence to keep.** Record the test pair, node names, enabled mode, peer health, counter change and successful application response. Never save private keys in a report. A successful request alone does not prove encryption. Delete the disposable cluster after testing.

[WireGuard transparent encryption](https://docs.cilium.io/en/stable/security/network/encryption-wireguard/) · [IPsec](https://docs.cilium.io/en/stable/security/network/encryption-ipsec/)

---

**19 / 26** · Network Security and Policy · [Previous lesson](18-policy.md) · [Course index](../README.md) · [Next lesson](20-tls.md)
