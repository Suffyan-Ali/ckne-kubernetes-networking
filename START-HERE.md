# Start with one request

Suppose you run a web application. A customer says the page is unavailable. There are two servers, both showing Running. Your job is to find the first step that failed.

## A few words you will use often

| Word | Everyday explanation |
|---|---|
| Cluster | A group of machines managed by Kubernetes |
| Node | One machine in the cluster |
| Container | An isolated environment for a process and its files |
| Pod | One or more containers that run together and normally share one network identity |
| Deployment | A controller-managed description of the Pods you want, including how many |
| Namespace | A scope for object names, such as the namespace ckne |
| Label | A key and value attached to an object, such as app=web |
| Selector | A rule that picks objects by their labels |
| Controller | Software that watches current state and works to make it match the desired state |
| Manifest | A file, often YAML, that describes an object for Kubernetes |
| CRD | A definition that adds a new kind of object to the Kubernetes API |
| Context | A kubectl setting that chooses a cluster and credentials and may set a namespace |

A **Kubernetes namespace** groups API objects. A **Linux network namespace** gives a process its own view of the network. They solve different problems.

## Read an address without guessing

Take `http://web.ckne.svc.cluster.local:80/ready`.

- `http` names the application protocol.
- `web` is the Service. `ckne` is its namespace. `svc` indicates a Service name under the example cluster domain `cluster.local`.
- `80` is the port the client calls. A port lets one address support different programs.
- `/ready` is the HTTP path. The web server decides what to return there.

An IP address is a numeric destination. A packet is a small unit of data a network carries. A route tells a machine how to reach a network. A gateway can be the next machine on that route. A Kubernetes Gateway object specifically describes an entry point managed by a controller.

**TCP** creates a connection and delivers an ordered stream of bytes. **UDP** sends separate messages. **DNS** translates names into records such as IP addresses. **HTTP** describes requests and responses. **TLS** protects a connection and checks identity. **HTTPS** is HTTP protected by TLS.

## First five minutes on Ubuntu

Open a terminal in the extracted repository folder. List the files. Run the evidence reader. These commands work without Kubernetes.

```bash
pwd
ls
python3 --version
python3 practice/inspect_case.py
```

Find `r42` in the output. It waited in a queue for 2,020 milliseconds. That is 2.02 seconds. The Gateway gave up after 2 seconds. This tells you where to investigate first.

For hands-on networking follow [the cluster instructions](labs/README.md). Once both servers run, try this.

```bash
kubectl config current-context
kubectl -n ckne get pods -o wide
kubectl -n ckne get service web
kubectl -n ckne exec client -- wget -T 3 -qO- http://web/
```

Read the last command in three pieces. `-n ckne` selects a namespace. `exec client --` asks Kubernetes to run everything after the separator in the client Pod. `wget -T 3 -qO-` requests the page with a timeout and sends its body to your terminal. Expect a name starting with `web-`. Find that name in the first listing and identify its node.

## How to study each lesson

1. Predict which two addresses and ports are involved.
2. Read the example and follow it through the cluster.
3. Run one test. Write down what its success proves.
4. Change one thing. Predict the new result before running another command.
5. Restore the lab, test again and explain the fault in your own words.

Continue to [Lesson 1](notes/01-pod-network.md) or open the [full course index](README.md).
