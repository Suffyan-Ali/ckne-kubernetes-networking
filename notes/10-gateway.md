# Route an HTTP request through Gateway API

Two applications share an entrance. Requests for `web.ckne.test` should go to our web Service. Other names should not reach it. A Service works at the transport layer. A Gateway implementation can read HTTP and make a routing decision.

## Who owns what?

```mermaid
flowchart TD
  A["GatewayClass selects the controller"] --> B["Gateway has listeners"]
  C["HTTPRoute requests attachment"] --> B
  D["Client sends Host and path"] --> E["Gateway proxy"]
  B -->|Configures| E
  E -->|Matching rule| F["Backend of web Service"]
```

A **GatewayClass** is cluster-scoped. Its controller name tells a particular implementation to act. A **Gateway** defines listeners with ports, protocols, optional hostnames and which routes may attach. An **HTTPRoute** identifies a parent, matching conditions and backend references. A controller turns these objects into proxy configuration. Installing API definitions alone leaves nothing to do this work.

In [http.yaml](../labs/gateway/http.yaml), the route accepts the path prefix `/`. Its backend points to **Service port 80**. The proxy may reach the Pod IP directly on 8080. Do not assume every controller traverses the Service VIP.

## Run with Envoy Gateway

Use the fresh kind lab without the policy exercise active. This optional install creates cluster-scoped types. Do this once, only if no other Gateway API installation is present. Check the [Envoy guide](https://gateway.envoyproxy.io/docs/tasks/quickstart/) for compatibility.

```bash
helm install eg oci://docker.io/envoyproxy/gateway-helm --version v1.10.1 \
  -n envoy-gateway-system --create-namespace
kubectl -n envoy-gateway-system wait --timeout=5m deployment/envoy-gateway --for=condition=Available
kubectl apply -f labs/gateway/http.yaml
kubectl get gatewayclass ckne-envoy
kubectl -n ckne describe gateway edge
kubectl -n ckne describe httproute site
kubectl -n envoy-gateway-system get svc
```

Wait for the proxy Service. In kind an external address can remain pending. Forward directly to this proxy for a local routing test.

```bash
proxy=$(kubectl -n envoy-gateway-system get svc \
  -l gateway.envoyproxy.io/owning-gateway-namespace=ckne,gateway.envoyproxy.io/owning-gateway-name=edge \
  -o jsonpath='{.items[0].metadata.name}')
kubectl -n envoy-gateway-system port-forward "service/$proxy" 8888:80
```

In a second terminal run the following. No kubectl context is needed for curl.

```bash
curl -i -H 'Host: web.ckne.test' http://127.0.0.1:8888/
curl -i -H 'Host: wrong.test' http://127.0.0.1:8888/
```

The first request should return HTTP 200 and a Pod name. The second should fail to match, commonly with 404. This test bypasses public DNS and external load balancing. Stop forwarding with Ctrl+C.

## If a route fails

1. Read the conditions for the correct parent. `Accepted` describes attachment. `ResolvedRefs` checks references. `Programmed` on the Gateway describes whether configuration has reached the data plane. Compare `observedGeneration` with the object's generation.
2. Check the overlap between listener and route hostnames. Use `sectionName` to target a specific listener. Review allowed namespaces.
3. A cross-namespace route attachment needs the listener to permit it. A reference to a Service in another namespace generally needs a **ReferenceGrant** created by that destination namespace. These are different permissions.
4. Inspect the backend port and ready endpoints. A 503 often suggests an unavailable upstream. Read the controller's reason before acting.

**Extend it.** Use separate backend Services and weights 9 and 1 for an approximate 90/10 split. Exact path matches beat prefix matches of the same path. A prefix `/api` matches `/api/items` but not `/apix`. An existing Ingress resource also needs an Ingress controller. Its fields are different.

Keep the Gateway for [HTTPS](20-tls.md) or remove the lab resources with `kubectl delete -f labs/gateway/http.yaml`. Delete the dedicated cluster to remove the optional controller and its definitions.

[HTTP routing guide](https://gateway-api.sigs.k8s.io/guides/http-routing/) · [Gateway API](https://gateway-api.sigs.k8s.io/)

---

**10 / 26** · Service Networking and DNS · [Previous lesson](09-dns.md) · [Course index](../README.md) · [Next lesson](11-service-failure.md)
