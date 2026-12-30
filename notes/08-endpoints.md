# Decide when an endpoint should receive traffic

A Pod can be Running and still be warming up. Imagine an AI server that takes two minutes to load a model. Giving that process a connection too early causes failures. Kubernetes uses readiness to tell traffic consumers when the Pod can work.

## Choose the right probe

| Probe | The question it answers | After repeated failure |
|---|---|---|
| Startup | Has the application started? | Container can restart. Other probes wait until startup succeeds |
| Readiness | Can this instance take new work? | Pod becomes unready and normally leaves regular Service selection |
| Liveness | Is this process stuck beyond recovery? | Kubelet restarts the container according to its restart settings |

A database outage should rarely trigger every API server's liveness failure. Restarts can make the outage worse. Use a cheap readiness endpoint that represents work the instance can accept. A readiness gate can also require a condition set by another controller.

## Watch one server go out of rotation

Start with the healthy lab and two ready Pods. The HTTP server reads its files from a temporary directory. Only the readiness file changes.

```bash
p=$(kubectl -n ckne get pod -l app=web -o jsonpath='{.items[0].metadata.name}')
kubectl -n ckne exec "$p" -- rm /www/ready
kubectl -n ckne wait --for=condition=Ready=false "pod/$p" --timeout=45s
kubectl -n ckne get pods -o wide
kubectl -n ckne get endpointslices -l kubernetes.io/service-name=web -o yaml
for i in 1 2 3 4; do kubectl -n ckne exec client -- wget -T 3 -qO- http://web/; done
```

Allow the controller and forwarding rules to catch up. Find the item whose `targetRef.name` matches the affected Pod. The address can still appear in the slice. Its `ready` value should now be false. New calls should reach the other server. The first process can still answer a direct GET to its own root path on 8080.

## Recover and check

```bash
kubectl -n ckne exec "$p" -- sh -c 'echo ok > /www/ready'
kubectl -n ckne wait --for=condition=Ready "pod/$p" --timeout=45s
kubectl -n ckne get endpointslices -l kubernetes.io/service-name=web -o yaml
bash labs/check.sh base
```

## Understand shutdown

`terminating` tells consumers that deletion has started. `serving` describes whether the endpoint can still serve during shutdown. Normally `ready` means serving and not terminating. Some proxies can use serving, terminating endpoints when no ordinary targets remain. Setting `publishNotReadyAddresses` changes readiness publication for special discovery needs, such as peers that must find each other during startup.

A graceful server stops accepting new work, finishes current requests and exits before its grace time runs out. Endpoint updates and process termination can overlap. A long stream may need more drain time than a short HTTP request. Inspect **all** slices because one large Service can have several and different address families.

**Question.** Will readiness failure close every open TCP connection? No. The proxy normally changes selection for new flows. Existing connections and application shutdown need separate handling.

[EndpointSlice conditions](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) · [Probe configuration](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)

---

**08 / 26** · Service Networking and DNS · [Previous lesson](07-services.md) · [Course index](../README.md) · [Next lesson](09-dns.md)
