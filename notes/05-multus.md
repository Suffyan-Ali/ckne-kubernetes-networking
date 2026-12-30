# Give one Pod two network interfaces

Imagine a worker that serves an API and reads large files. Its API uses the normal cluster network. Storage traffic needs a different network card. Multus can ask another plugin to add an interface to the same Pod.

## What each component does

- The **primary network** normally supplies `eth0`, the Pod IP and the default route.
- **Multus** is a coordinator. It reads the Pod's requested networks and calls delegate plugins.
- A **NetworkAttachmentDefinition** or NAD describes an additional network. A Pod annotation requests the attachment when the sandbox is created.
- **macvlan** creates a virtual interface with its own hardware address on a parent link. The upstream switch or cloud must permit extra addresses. **ipvlan** can share the parent's hardware address. **SR-IOV** gives a workload a hardware virtual function and also needs hardware support, device allocation and the right driver.
- A second IPAM system supplies the extra address. Whereabouts can coordinate allocation across nodes. Identical host-local pools on separate nodes can hand out duplicate addresses on one shared network.

## Read a working design

In [the example](../examples/multus.yaml), `storage@net1` asks for the storage NAD and names its interface. The Pod must land on a node with the matching label and parent interface `ens5`. The example uses a documentation range. Replace it with a reserved, isolated lab subnet. The normal kind setup lacks this second link.

On a prepared Multus cluster with the NAD CRD, macvlan and Whereabouts, check the parent and address pool on each eligible node. Then run the following after adapting the file.

```bash
kubectl api-resources | grep -i networkattachment
kubectl get nodes -l ckne-lab-link=storage
kubectl apply -f examples/multus.yaml
kubectl -n ckne describe pod dual
kubectl -n ckne exec dual -- ip addr
kubectl -n ckne exec dual -- ip route
kubectl -n ckne get pod dual -o go-template='{{index .metadata.annotations "k8s.v1.cni.cncf.io/network-status"}}'
```

Look for two interfaces, distinct addresses and the normal default route. Test a known peer on the storage subnet, then test a normal cluster Service. If a new default route took over, DNS or replies to ordinary clients may leave through the wrong card. Add a narrow destination route or use source-based routing when appropriate.

macvlan often prevents a child from talking directly to its parent host interface. Try another valid peer. Additional interfaces may need their own policy controls. Check the plugin that actually handles each path.

**Reset.** Delete the test Pod first with `kubectl -n ckne delete pod dual`. Once it has gone, delete only the NAD created here using `kubectl -n ckne delete networkattachmentdefinition storage`.

**Question.** Will editing the Pod annotation rewire an existing sandbox? Ordinary CNI attachment happens at creation. Plan to recreate the test Pod unless the environment explicitly supports dynamic attachments.

[Multus quick start](https://github.com/k8snetworkplumbingwg/multus-cni/blob/master/docs/quickstart.md) · [Whereabouts](https://github.com/k8snetworkplumbingwg/whereabouts)

---

**05 / 26** · Core Infrastructure and CNI · [Previous lesson](04-linux.md) · [Course index](../README.md) · [Next lesson](06-dataplane.md)
