# Verify the study files

On Ubuntu, use Python 3 with PyYAML and Bash. If needed, install the Ubuntu package `python3-yaml`. From the repository root run the commands below.

```bash
python3 checks/verify.py
python3 practice/inspect_case.py
```

The first script checks local Markdown links, lesson coverage, Bash syntax, YAML parsing, selected relationships between manifests, exercise scoring and worked numbers. The second prints the synthetic evidence. Neither command contacts a cluster.

## What still requires a cluster

Parsing YAML does not prove that a cluster serves the API version, admits the resource or enforces its behavior. Check your actual controllers and versions. Create the [dedicated lab](../labs/README.md) and run `bash labs/check.sh base`. Follow [the policy lesson](../notes/18-policy.md) to exercise the other modes. Use server dry runs against the prepared environments before the optional examples. Check both resource conditions and live traffic.

When you repeat a lab, record the date, Kubernetes version, CNI version, client, destination, expected response, observed response and cleanup. Keep credentials, actual customer logs, Kubernetes configuration files, TLS keys and raw captures out of Git.
