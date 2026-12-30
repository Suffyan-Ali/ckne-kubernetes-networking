# Resolve Service names and customize CoreDNS

A client in the `ckne` namespace requests `web`. The application asks its resolver for an address. The resolver reads the nameserver and search suffixes from `/etc/resolv.conf`. It can try `web.ckne.svc.cluster.local`. CoreDNS watches Kubernetes objects and answers for cluster names. The answer for an ordinary Service is usually a virtual address. The client then makes a separate application connection.

## Read a lookup

```bash
kubectl -n ckne exec client -- cat /etc/resolv.conf
kubectl -n ckne exec client -- nslookup web.ckne.svc.cluster.local.
kubectl -n ckne get svc web
kubectl apply -f labs/headless.yaml
kubectl -n ckne exec client -- nslookup peers.ckne.svc.cluster.local.
kubectl -n ckne get pod -l app=web -o wide
kubectl -n ckne delete -f labs/headless.yaml
```

In the base lab, expect one ClusterIP for `web` and ready Pod IPs for `peers`. A client in another namespace can use `web.ckne` or the full name. The final dot marks an absolute name. The cluster domain can differ from `cluster.local`.

A records contain IPv4 addresses. AAAA records contain IPv6 addresses. SRV records provide a target and port for named Service ports. In a Pod with dig, try `dig +short SRV _http._tcp.web.ckne.svc.cluster.local.`. A headless Service and a StatefulSet can give replicas stable DNS identities even as addresses change.

## Why a lookup takes time

With `ndots:5` a typical resolver tries search suffixes first for names with fewer than five dots. This can multiply external queries. Client libraries differ. Compare a short name with an absolute one. A cache can keep an old answer or a negative response until the time to live, or TTL, expires.

`ClusterFirst` normally uses cluster DNS and forwards other names upstream. `Default` inherits node DNS settings. A host-network Pod may need `ClusterFirstWithHostNet`. `None` requires an appropriate `dnsConfig`. NodeLocal DNSCache can place a local resolver address in the Pod, which matters when you restrict egress.

## Add a test zone in a disposable cluster

The Corefile is the text configuration in the CoreDNS ConfigMap. The `kubernetes` plugin serves cluster records. `forward` sends other requests upstream. `cache` saves answers, `loop` detects certain forwarding cycles and `reload` watches for changes. Check which plugins your distribution uses.

```bash
kubectl -n kube-system get svc kube-dns
kubectl -n kube-system get pods -l k8s-app=kube-dns
kubectl -n kube-system get cm coredns -o jsonpath='{.data.Corefile}'
cat examples/Corefile.fragment
kubectl -n kube-system edit cm coredns
```

In the editor append the [test zone](../examples/Corefile.fragment) **inside** the `Corefile: |` text. Indent every line to match the existing server block. Place it alongside the existing root block, outside that block's braces. Leave the original configuration intact. With reload enabled allow a couple of minutes. Managed clusters may instead require a supported override ConfigMap.

```bash
kubectl -n kube-system logs -l k8s-app=kube-dns --tail=30
kubectl -n ckne exec client -- nslookup printer.lab.test.
kubectl -n ckne exec client -- nslookup web.ckne.svc.cluster.local.
```

Expect `192.0.2.15` for the test name. It is only a record. A printer is not running there. Remove just the added block with the same edit command and confirm cluster names still work. For a real delegated internal zone, a separate block could forward that zone to an approved resolver instead of listing static hosts.

**Interpret errors.** NXDOMAIN means the queried name was absent. SERVFAIL means the server could not finish the query. A timeout suggests no timely response. Check UDP and TCP 53, resolver address, DNS endpoints and upstream reachability. Test internal and external names separately.

[Pod DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) · [DNS customization](https://kubernetes.io/docs/tasks/administer-cluster/dns-custom-nameservers/) · [CoreDNS hosts](https://coredns.io/plugins/hosts/)

---

**09 / 26** · Service Networking and DNS · [Previous lesson](08-endpoints.md) · [Course index](../README.md) · [Next lesson](10-gateway.md)
