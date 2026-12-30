# Choose a Service and get the ports right

Layer 4, or L4, means transport. A TCP Service can direct a connection based on the address, protocol and port. It does not have to read a URL. Layer 7 understands an application protocol such as HTTP and can use the hostname or path.

## Read the lab Service aloud

Open [base.yaml](../labs/base.yaml). The Service named `web` finds Pods in the same namespace with `app: web`. The client connects to TCP port 80. The Service's `targetPort` is the name `http`. This resolves to port 8080 on the selected Pod. The BusyBox server actually listens on 8080. Declaring a `containerPort` alone never starts a listener.

| Need | Choice | Important detail |
|---|---|---|
| One internal address | ClusterIP | Default type. Use the Service port |
| A port on eligible node addresses | NodePort | Usually 30000–32767 by default. Check node address filters and firewalls |
| An external or private load balancer | LoadBalancer | A provider must allocate and program it. Some implementations bypass NodePorts |
| The actual backend addresses | Headless Service | Set `clusterIP: None`. Clients choose addresses and use the actual listener port |
| DNS alias to a different hostname | ExternalName | Returns a CNAME. The application still needs the correct HTTP Host and TLS identity |

TCP is connection-oriented. UDP sends individual datagrams, with temporary flow state often used by proxies. SCTP requires cluster and network support. Name each port on a multi-port Service and match its protocol. A selectorless Service can use manually managed EndpointSlices with the correct service-name label. Assign ownership and keep those endpoints up to date.

## Inspect a NodePort without opening a cloud load balancer

On the isolated kind cluster only, create a second Service and connect from the client to a node's internal address. This exercises a different destination. It does not verify an external firewall or public client path.

```bash
kubectl -n ckne expose deployment web --name=web-node --type=NodePort --port=80 --target-port=8080
port=$(kubectl -n ckne get svc web-node -o jsonpath='{.spec.ports[0].nodePort}')
nodeip=$(kubectl get node ckne-worker -o jsonpath='{.status.addresses[?(@.type=="InternalIP")].address}')
kubectl -n ckne exec client -- wget -T 3 -qO- "http://$nodeip:$port/"
kubectl -n ckne delete svc web-node
```

Expect a backend name if the node address is eligible. Docker networking may prevent the host laptop from reaching that same address. An assigned NodePort does not necessarily appear in `ss -lnt` as a listening application process.

## Balance reachability and locality

`externalTrafficPolicy: Local` limits external traffic to local eligible endpoints. It can preserve the original source address, but nodes without backends must be taken out of rotation. `Cluster` allows remote forwarding. `internalTrafficPolicy: Local` similarly restricts internal Service traffic. A supported `trafficDistribution` preference can favor nearby endpoints while allowing fallback. `sessionAffinity: ClientIP` helps repeat clients reach the same backend. Many clients behind one translator can share an address.

**Practice.** An application resolves a headless name but gets a refusal on port 80. Test port 8080 on each returned Pod. There is no virtual IP performing port translation here.

[Service reference](https://kubernetes.io/docs/concepts/services-networking/service/)

---

**07 / 26** · Service Networking and DNS · [Previous lesson](06-dataplane.md) · [Course index](../README.md) · [Next lesson](08-endpoints.md)
