# Design a network around allowed conversations

Start by asking what must work. A storefront receives HTTPS requests, reads an internal API, and the API reads a database. Only the API needs the database password. Only the edge needs a browser-facing certificate.

## Draw the boundary before writing a rule

```mermaid
flowchart TD
  A["Customer"] -->|HTTPS 443| B["Edge proxy"]
  B -->|HTTP or protected upstream| C["Storefront"]
  C -->|Authenticated request| D["API"]
  D -->|Database TLS| E["Database"]
  C -->|DNS| F["Resolver"]
  D -->|DNS| F
```

Write a traffic matrix. This example is a separate architecture exercise. Port numbers are application choices.

| Source | Destination | Protocol and port | Evidence of success |
|---|---|---|---|
| Edge proxy | Storefront | TCP 8080 | Allowed host serves page |
| Storefront | API | TCP 8443 | Expected client identity and HTTP 200 |
| API | Database | TCP 5432 | Authorized read succeeds |
| Workloads needing DNS | Approved resolver | UDP and TCP 53 | Internal name resolves |
| Storefront | Database | None allowed | Fresh connection is blocked and logged |

Include monitoring, certificate renewal, identity agents, required control-plane calls and dependency lookups. Decide which workloads need outbound internet access. A namespace organizes names and policy scope. Creating it alone does not isolate traffic.

## Pick the control for the job

- **NetworkPolicy** narrows which Pods can exchange traffic on specific ports. Check that the plugin actually enforces it.
- **Routing and firewalls** control which networks can be reached. A private address does not authenticate its owner.
- **Transport encryption** protects bytes along a defined path. Map every place where traffic becomes clear again.
- **Workload identity** proves which service is calling. Authorization decides what that caller may do.
- **Kubernetes RBAC** governs Kubernetes API actions. A permission to read Pods is separate from permission to call an application's HTTP endpoint.

Labels can be security-sensitive. Someone allowed to create arbitrary Pods with a trusted label or ServiceAccount may gain that workload's access. Limit who can deploy into trusted namespaces, control ServiceAccount use and protect label changes with appropriate admission rules.

## Plan a rollout

Observe actual traffic over a representative period. Include backups and occasional jobs. Draft small named rules for each necessary conversation. Apply the allows before a broad default deny where possible. Remember that even an allow policy can immediately isolate the Pods it selects for that direction. Test one team or namespace first. Keep the previous manifests, inspect denied flows and define a rollback trigger.

**Exercise.** A user can list database Pods with kubectl but cannot open TCP 5432 from a frontend. Which test explains that? Check the frontend's egress and database's ingress. Listing the objects tested the API server's authorization only.

**Review.** An attacker is not needed to discover a policy gap. Run a positive test from an authorized lab identity and a negative test from the lab visitor. Record the observed decision and its reason.

[NetworkPolicy scope](https://kubernetes.io/docs/concepts/services-networking/network-policies/) · [Kubernetes RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)

---

**17 / 26** · Network Security and Policy · [Previous lesson](16-multicluster.md) · [Course index](../README.md) · [Next lesson](18-policy.md)
