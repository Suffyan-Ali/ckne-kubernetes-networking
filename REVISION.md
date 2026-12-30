# Quick reference for a failed request

Use this page for practice. During an exam, follow the current Linux Foundation resource policy. Confirm the target context and namespace for each task. Replace sample names with the assigned objects.

## First look

```bash
kubectl config current-context
kubectl get nodes -o wide
kubectl -n ckne get pods,svc -o wide --show-labels
kubectl -n ckne get endpointslice -l kubernetes.io/service-name=web -o yaml
kubectl -n ckne get networkpolicy
kubectl -n ckne describe pod client
kubectl -n ckne get events --sort-by=.metadata.creationTimestamp
```

## Follow the connection from the real caller

```bash
kubectl -n ckne exec client -- cat /etc/resolv.conf
kubectl -n ckne exec client -- nslookup web.ckne.svc.cluster.local.
podip=$(kubectl -n ckne get pod -l app=web -o jsonpath='{.items[0].status.podIP}')
vip=$(kubectl -n ckne get svc web -o jsonpath='{.spec.clusterIP}')
kubectl -n ckne exec client -- wget -T 3 -O- "http://$podip:8080/"
kubectl -n ckne exec client -- wget -T 3 -O- "http://$vip:80/"
kubectl -n ckne exec client -- wget -T 3 -O- http://web/
```

| If you see | Ask next |
|---|---|
| Pod Pending with no node | Why did scheduling fail? |
| Sandbox errors | Can the runtime find the CNI and allocate an IP? |
| Immediate refusal | Is anything listening at that address and port? Was there a rejection? |
| Timeout on remote nodes only | Does the return route work? What does the tunnel show? |
| Lookup works but VIP fails | Which endpoints are ready and which port is programmed? |
| TLS error | Is the issuer trusted, SAN correct, clock accurate and Secret loaded? |
| HTTP error | Which proxy or handler returned the status? |
| Some users only | Compare identity, node, zone, address family and application version |
| Long delay before first token | Separate connect, handshake, routing, queue and model time |

## Find the installed API before editing

```bash
kubectl api-resources
kubectl explain service.spec.ports
kubectl explain networkpolicy.spec.ingress --recursive
kubectl explain httproute.spec.rules
kubectl -n ckne get gateway,httproute -o yaml
kubectl -n ckne get secret site-tls -o jsonpath='{.type}'
kubectl apply --dry-run=server -f labs/headless.yaml
```

The Gateway and Secret commands assume those optional exercises exist. Use dry run to catch API problems, then verify actual status and send a real request after the intended change. Avoid printing Secret contents.

## Remember these distinctions

- A Service selector finds Pods. A route reference points to a Service port. A listener accepts a connection.
- A DNS response proves a name lookup. A TCP handshake proves a connection. A valid TLS handshake checks identity according to the client settings. An HTTP 200 is evidence for that request only.
- A local-only policy restricts eligible targets. A locality preference can fall back.
- Source egress and destination ingress must both permit an isolated flow. Standard NetworkPolicy allows combine.
- A BGP session can be up with zero advertised routes. A route can exist with a broken application.
- A public endpoint can use TLS while a backend still receives plaintext.
- A trace with nested spans can be shorter than the sum of those spans.
- A recovered service still needs a negative test to confirm the intended restriction survived.

Finish with the [practice assessment](practice/mock.md) and review the [official instructions](https://docs.linuxfoundation.org/tc-docs/certification/important-instructions-ckne).
