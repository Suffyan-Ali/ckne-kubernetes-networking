# How one Pod reaches another

When you type `wget http://web` in a Pod, several things happen. The client looks up a name, chooses an address and opens a connection. A server accepts the connection and sends data back. You can test each step separately.

## Start inside the Pod

Linux gives a normal Pod its own **network namespace**. This is an isolated set of interfaces, IP addresses, routes and sockets. A socket is an address and port used by a program. Containers in one Pod usually share that namespace. One can talk to another using `127.0.0.1`, called localhost. If both try to listen on the same IP, TCP port and address family, the second usually fails. Two different Pods can both use port 8080.

The loopback interface is `lo`. The main Pod interface is often `eth0`. On many Linux clusters it connects to the node by a pair of virtual Ethernet interfaces called a **veth pair**. A frame entering one end comes out of the other. Other designs use a cloud network card or a different virtual device. A Pod with `hostNetwork: true` uses the node network namespace and shares its ports.

## Follow a packet in the lab

```mermaid
flowchart TD
  A["Client Pod"] --> B["Source node"]
  B --> C{"Where is the server?"}
  C -->|Local| D["Local Pod interface"]
  C -->|Remote| E["Node network or tunnel"]
  E --> F["Destination node"]
  F --> G["Remote Pod interface"]
```

1. A client opens a TCP connection from a temporary source port to a server Pod IP on 8080. For now ignore Service names.
2. Linux chooses the most specific matching route. If it needs a next hop on Ethernet, ARP finds its hardware address for IPv4. IPv6 uses Neighbor Discovery.
3. A bridge can switch frames locally. A routed design chooses a next hop using IP routes. A network plugin can also make decisions in kernel programs.
4. For a remote Pod, native routing relies on the network knowing how to reach Pod prefixes. An overlay wraps the inner packet in a second packet addressed to the other node. VXLAN and Geneve are common examples. The destination unwraps it.
5. The server replies. Each direction needs a usable path. Policies and firewalls can affect both directions.

Kubernetes expects normal Pod IPs to work across nodes without a translation between the two Pod addresses. Service translation and internet access are separate cases. An overlay adds headers. If a path fits 1,500 bytes and the tunnel needs 50, the inner packet can use at most 1,450 in this example. This size limit is the **MTU**. Measure the real overhead.

## Try it

```bash
kubectl -n ckne get pods -o wide
kubectl -n ckne exec client -- ip addr
kubectl -n ckne exec client -- ip route
for ip in $(kubectl -n ckne get pod -l app=web -o jsonpath='{.items[*].status.podIP}'); do
  kubectl -n ckne exec client -- wget -T 3 -qO- "http://$ip:8080/"
done
```

Match each reply to its node. If only the remote IP fails, check the route between nodes, tunnel health, firewall and return path. A successful IP test says nothing about DNS.

**Explain it back.** Why might a readiness check inside a container pass while another Pod cannot connect? A server bound only to localhost answers inside that Pod. It needs to listen on the Pod IP or a suitable wildcard address for other Pods.

[Upstream networking model](https://kubernetes.io/docs/concepts/services-networking/)

---

**01 / 26** · Core Infrastructure and CNI · [Introduction](../START-HERE.md) · [Course index](../README.md) · [Next lesson](02-cni.md)
