#!/usr/bin/env bash
set -euo pipefail
[[ "$(kubectl config current-context)" == kind-ckne ]] || { echo 'Select the dedicated kind-ckne lab first.' >&2; exit 1; }
k() { kubectl --context kind-ckne -n ckne "$@"; }
mode=${1:-base}
case "$mode" in base|deny|allow) ;; *) echo "Use base, deny or allow." >&2; exit 2;; esac
k rollout status deployment/web --timeout=120s
k wait --for=condition=Ready pod/client pod/visitor --timeout=90s
vip=$(k get svc web -o jsonpath='{.spec.clusterIP}')
ips=$(k get pod -l app=web -o jsonpath='{range .items[*]}{.status.podIP}{"\n"}{end}')
[[ $(grep -c . <<<"$ips") == 2 ]]
for p in client visitor; do
  k exec "$p" -- nslookup web.ckne.svc.cluster.local >/dev/null
  for addr in web "$vip" $(sed 's/$/:8080/' <<<"$ips"); do
    if [[ "$mode" == deny || ("$mode" == allow && "$p" == visitor) ]]; then
      # Verify the remote shell ran. An API or exec error must not count as a denial.
      result=$(k exec "$p" -- sh -c 'if wget -T 3 -qO- "http://$1/"; then echo REACHED; else echo BLOCKED; fi' sh "$addr")
      [[ "$result" == BLOCKED ]] || { echo "Unexpected access from $p to $addr"; exit 1; }
      echo "$p to $addr failed as expected"
    else
      result=$(k exec "$p" -- wget -T 3 -qO- "http://$addr/")
      [[ "$result" == web-* ]] || { echo "Unexpected response from $addr"; exit 1; }
      echo "$p to $addr reached $result"
    fi
  done
done
echo "Checks passed for $mode. Use a flow log to confirm the reason for any failure."
