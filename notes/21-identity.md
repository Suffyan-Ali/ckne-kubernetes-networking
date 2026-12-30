# Prove which workload is calling

The network allows a connection from one Pod to another. The server still needs to decide who is calling and which actions it permits. **Authentication** verifies an identity. **Authorization** checks what that identity may do. A genuine identity can still receive a denial.

## Follow one identity

**SPIFFE** defines a way to name workloads and represent their identities. A SPIFFE ID is a URI such as `spiffe://lab.example/ns/ckne/sa/reader`. Here `lab.example` is the trust domain. The rest is a path chosen by the identity system. That Kubernetes-style naming pattern is a convention.

An **SVID** is a document that proves a SPIFFE identity. An X.509 SVID is a certificate used with a key. A JWT-SVID is a signed token for a particular audience. A trust bundle contains public verification material. **SPIRE** is an implementation that issues and rotates identity documents.

1. A SPIRE server checks evidence about a node before trusting its agent. This verification is called node attestation.
2. A workload connects to the local agent's Workload API. The agent examines evidence about the calling process. Kubernetes selectors can include the namespace and ServiceAccount.
3. Registration entries map matching selectors to the intended identity. The workload or its proxy gets short-lived credentials and trust material.
4. In mutual TLS both sides present and verify certificates. Each side can learn the other identity. An authorization rule then permits or rejects the requested action.
5. The workload must use rotated credentials and current trust bundles. Old connections can outlive the moment new certificates are issued.

## Try an identity decision

[mesh.yaml](../examples/mesh.yaml) is an Istio sidecar example with the usual `cluster.local` trust domain. It illustrates the same identity principle. It does not install SPIRE or connect Istio to an external issuer.

Use a dedicated lab with Istio sidecars already injected in the clients and servers. Check that the web Service port is named `http` and the mesh can recognize HTTP. Remove other policy experiments. Confirm the reader Pod really runs as ServiceAccount `reader`, the visitor uses `default` and both work before restricting access.

```bash
kubectl -n ckne get pod -o custom-columns='POD:.metadata.name,SA:.spec.serviceAccountName,CONTAINERS:.spec.containers[*].name'
kubectl apply --dry-run=server -f examples/mesh.yaml
kubectl apply -f examples/mesh.yaml
kubectl -n ckne exec client -c client -- wget -T 4 -O- http://web/
kubectl -n ckne exec visitor -c visitor -- wget -T 4 -O- http://web/
kubectl -n ckne get peerauthentication,authorizationpolicy
```

For the sidecar example, strict mTLS requires a protected connection to the selected server. The ALLOW rule permits the reader principal to send GET to `/` and `/ready` on 8080. The visitor can complete mTLS yet receive HTTP 403. The Istio principal field omits the URI scheme. Check probe rewriting and readiness if the Pods go unready. Review existing DENY and ALLOW policies before inferring the result.

**Diagnose by stage.** No identity issued suggests an agent, attestation, registration or socket problem. A failed handshake suggests trust, certificate time or incompatible modes. HTTP 403 after handshake points toward authorization or application logic. Inspect proxy logs and compare the actual principal, method and path.

Remove only the test rules with `kubectl delete -f examples/mesh.yaml`. Recheck the baseline. Do not reuse a production ServiceAccount for this exercise.

[SPIRE concepts](https://spiffe.io/docs/latest/spire-about/spire-concepts/) · [Istio mutual TLS](https://istio.io/latest/docs/reference/config/security/peer_authentication/) · [HTTP authorization](https://istio.io/latest/docs/tasks/security/authorization/authz-http/)

---

**21 / 26** · Network Security and Policy · [Previous lesson](20-tls.md) · [Course index](../README.md) · [Next lesson](22-signals.md)
