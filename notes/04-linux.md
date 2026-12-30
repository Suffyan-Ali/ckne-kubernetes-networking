# Troubleshoot a connection with Linux tools

Write down the source Pod, destination, protocol, port, time and error. One useful report is “client on worker 1 could not open TCP to the web Pod on worker 2 at 09:10 UTC.” A general claim that the network is broken gives you little to test.

## Start at the client

```bash
kubectl -n ckne get pods -o wide
ip=$(kubectl -n ckne get pod -l app=web -o jsonpath='{.items[0].status.podIP}')
kubectl -n ckne exec client -- cat /etc/resolv.conf
kubectl -n ckne exec client -- nslookup web
kubectl -n ckne exec client -- wget -T 3 -O- "http://$ip:8080/"
kubectl -n ckne exec client -- wget -T 3 -O- http://web/
kubectl -n ckne exec deployment/web -- netstat -lnt
```

A lookup can succeed when the target port is closed. A failed ping can simply mean ICMP is filtered or the tool lacks permission. Repeat from the real client because a debugging Pod can have different policy labels.

## Look inside the right node

In kind the nodes are Docker containers. Use the node hosting the client, rather than the laptop's default network namespace. The examples below require the relevant tools in the node image. For packet capture, use only a private lab with permission. If tcpdump is missing on the node, enter just the node's network namespace with the host tools.

```bash
node=$(kubectl -n ckne get pod client -o jsonpath='{.spec.nodeName}')
docker exec "$node" ip -br link
docker exec "$node" ip route get "$ip"
docker exec "$node" ip neigh
docker exec "$node" iptables -t nat -L -n -v
docker exec "$node" iptables -L FORWARD -n -v
pid=$(docker inspect --format '{{.State.Pid}}' "$node")
sudo timeout 15 nsenter -t "$pid" -n tcpdump -ni any -c 12 -s 96 "host $ip and tcp port 8080"
```

During those 15 seconds, send the direct IP request in another configured terminal. `-n` avoids reverse lookups. `-i any` watches interfaces in this namespace. The count and snapshot size limit collection. Do not share raw captures. Even a short capture may include private data.

## Read the result

| Observation | Meaning and next check |
|---|---|
| SYN, SYN-ACK, ACK | TCP opened. Check HTTP or TLS next |
| Repeated SYN only | Trace both ends. A forward drop and a lost reply look alike here |
| Reset immediately | Check the listener and any active rejection |
| Small messages work, large transfers stall | Check tunnel MTU, path MTU discovery and dropped ICMP errors |
| No matching packets | Check the chosen namespace, address after translation, capture point and eBPF acceleration |

A TCP SYN starts a connection. The SYN-ACK is the server's answer. An ACK acknowledges received information. UDP sends messages without this handshake. For DNS check UDP and TCP 53.

iptables NAT counters often reflect the first packet of a new flow. A protocol-aware test with fresh connections is more helpful than watching a single keep-alive request. For native nftables inspect `nft list ruleset`. For an eBPF path use the plugin's service map and flow observability. Never flush rules to diagnose a packet.

**Challenge.** If the destination sees a SYN and emits a SYN-ACK that never reaches the client, inspect the return route, reverse-path checks and stateful firewalls before changing DNS.

[Service debugging](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/) · [tcpdump manual](https://www.tcpdump.org/manpages/tcpdump.1.html)

---

**04 / 26** · Core Infrastructure and CNI · [Previous lesson](03-ipam.md) · [Course index](../README.md) · [Next lesson](05-multus.md)
