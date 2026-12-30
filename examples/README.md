# Optional infrastructure examples

Use these files for reading, classroom exercises or a prepared private test environment. They depend on controllers, network devices or remote peers beyond the base cluster. There is no single cluster configuration that needs all of these examples.

| File | Requirement before you try it | Check the result |
|---|---|---|
| [multus.yaml](multus.yaml) | Multus, macvlan, Whereabouts, an extra interface, labelled node, reserved lab addresses | Two addresses, correct routes and a reachable test peer |
| [Corefile.fragment](Corefile.fragment) | Editable lab CoreDNS with hosts plugin | Test record resolves and normal lookups still work |
| [inference.yaml](inference.yaml) | Gateway with inference extension, matching listener, model servers and picker Service | Route conditions and measured first-token time |
| [bgp.yaml](bgp.yaml) | Cilium BGP enabled, isolated peer, allowed prefix, labelled node and LoadBalancer Service with assigned VIP | Peer up, prefix accepted, application reachable |
| [egress.yaml](egress.yaml) | Cilium egress support, dedicated node, configured source address, controlled destination | Source IP observed by that destination |
| [export.yaml](export.yaml) | Connected clusters with an MCS implementation serving the correct API version | Import exists and a remote backend answers |
| [mesh.yaml](mesh.yaml) | Istio sidecars, matching trust domain, HTTP server and both identities | Reader succeeds, visitor is denied |

Addresses from 192.0.2.0/24 and 203.0.113.0/24 illustrate documentation-only networks. Replace them with addresses assigned to your private test environment. The test hostname uses a reserved suffix. Never send example route advertisements to a real upstream.

Before a change check `kubectl config current-context`, `kubectl api-resources`, `kubectl explain` and `kubectl apply --dry-run=server -f FILE`. A dry run cannot check real reachability. Use a new test object name, inspect any existing objects first and remove only resources you created. For an edited shared object, restore the reviewed prior configuration.
