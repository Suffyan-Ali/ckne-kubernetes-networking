# Investigate a Service that stopped working

A caller says the website disappeared after a release. Preserve the exact hostname, path, port and client. Start with a healthy baseline. This drill makes a reversible mistake in one lab Service.

## Break only the selector

```bash
bash labs/check.sh base
kubectl -n ckne patch svc web --type=merge -p '{"spec":{"selector":{"app":"weeb"}}}'
kubectl -n ckne get svc web -o yaml
kubectl -n ckne get pods --show-labels
kubectl -n ckne get endpointslices -l kubernetes.io/service-name=web -o yaml
kubectl -n ckne exec client -- nslookup web
kubectl -n ckne exec client -- wget -T 3 -O- http://web/
```

Allow the updates to settle. The last command should fail. The normal ClusterIP and its DNS record can survive when no backend matches. The controller may publish a slice with no endpoints. Inspect the actual endpoint list.

```bash
ip=$(kubectl -n ckne get pod -l app=web -o jsonpath='{.items[0].status.podIP}')
kubectl -n ckne exec client -- wget -T 3 -qO- "http://$ip:8080/"
```

The direct request should work. This proves one Pod accepted traffic from this client. The Service looks for `app=weeb` while Pods have `app=web`. Correct just that field.

```bash
kubectl -n ckne patch svc web --type=merge -p '{"spec":{"selector":{"app":"web"}}}'
kubectl -n ckne get endpointslices -l kubernetes.io/service-name=web -o wide
bash labs/check.sh base
```

## Use the same method on another failure

| Result from the same client | Next useful test |
|---|---|
| IP works, name fails | Check full name, namespace, resolver and DNS policy |
| Direct Pod works, ClusterIP fails | Check Service port, targetPort, labels, readiness and forwarding on this node |
| Only one Pod IP fails | Check that process, its node, its policy and its return route |
| Only clients on one node fail | Compare agent health, local endpoint restrictions and node routes |
| Service works but external hostname fails | Inspect public DNS, listener, certificate, HTTPRoute, Gateway health and firewall |
| TCP works but HTTP returns 403 | Check proxy and application authorization logs |
| Port-forward works but Pod client fails | Retest from the real client. Port-forward follows a separate path |

A missing **named** target port can prevent a usable endpoint mapping. A wrong **numeric** target port may still produce endpoints pointing at an unused port. Compare `spec.ports`, the slice port and the actual socket.

**Challenge.** Change only the target port using `kubectl -n ckne patch svc web --type=json -p='[{"op":"replace","path":"/spec/ports/0/targetPort","value":8099}]'`. Observe the slice and the error. Restore the target by repeating the patch with `"value":"http"` and verify both clients again.

**Incident note.** Write the symptom, the last known good hop, the first failing hop, one change, the result and the rollback. A successful DNS lookup belongs under evidence for DNS only.

[Debugging Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/) · [Debugging DNS](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/)

---

**11 / 26** · Service Networking and DNS · [Previous lesson](10-gateway.md) · [Course index](../README.md) · [Next lesson](12-traffic.md)
