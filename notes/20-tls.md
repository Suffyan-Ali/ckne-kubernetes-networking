# Serve a verified HTTPS hostname

TLS provides confidentiality and integrity. The client also verifies that the server presents a certificate trusted for the requested name. During setup the client normally sends a server name using **SNI**. The server chooses a certificate. The client checks the issuer chain, validity dates and the Subject Alternative Name, or SAN. HTTP routing follows the handshake.

## Termination, passthrough and the next hop

With **termination**, a Gateway holds a private key and reads HTTP. With **passthrough**, the original TLS session continues to the backend, often routed by SNI with a supported TLSRoute. A gateway cannot inspect the encrypted URL path in this mode. With **re-encryption**, it ends the client session and opens a separate TLS connection to the backend. Verify support for BackendTLSPolicy, the expected backend name and its CA.

## Add HTTPS to the lab Gateway

First complete [HTTP routing](10-gateway.md). Keep the same shell with `proxy` set. Use an isolated cluster with no active web isolation policies. This example creates a one-day, self-signed lab certificate for a reserved test name. Keep it outside the repository. It is trusted only by the explicit curl command below.

```bash
umask 077
certdir=$(mktemp -d)
openssl req -x509 -newkey rsa:2048 -nodes -days 1 \
  -subj '/CN=web.ckne.test' -addext 'subjectAltName=DNS:web.ckne.test' \
  -keyout "$certdir/tls.key" -out "$certdir/tls.crt"
openssl x509 -in "$certdir/tls.crt" -noout -issuer -dates -ext subjectAltName
kubectl -n ckne create secret tls site-tls \
  --cert="$certdir/tls.crt" --key="$certdir/tls.key"
kubectl apply -f labs/gateway/https.yaml
kubectl -n ckne describe gateway edge
kubectl -n ckne describe httproute site
echo "$certdir/tls.crt"
kubectl -n envoy-gateway-system port-forward "service/$proxy" 8443:443
```

Wait for the listener to accept its reference and for the proxy Service to expose 443. In a second terminal set `certfile` to the printed public certificate path. The two lines below deliberately keep the hostname in the URL.

```bash
read -r -p 'Paste the printed public certificate path: ' certfile
curl --noproxy '*' --cacert "$certfile" --resolve web.ckne.test:8443:127.0.0.1 \
  https://web.ckne.test:8443/
openssl s_client -connect 127.0.0.1:8443 -servername web.ckne.test \
  -CAfile "$certfile" -verify_hostname web.ckne.test -verify_return_error </dev/null
```

Expect a backend name and successful verification. `--resolve` points the name at localhost while preserving SNI and the hostname check. Setting only an HTTP Host header when connecting to an IP is too late to fix TLS. Do not disable validation to hide the problem.

## Automate renewal

In a **separate** cert-manager lab with an existing Ready Issuer called `lab-ca`, use [certificate.yaml](../labs/gateway/certificate.yaml) instead of manually creating the Secret. The Certificate requests a DNS identity, cert-manager submits a request and stores the issued certificate and key in `site-tls`. An Issuer is namespaced. A ClusterIssuer is cluster-wide. Check `kubectl -n ckne describe certificate web`, CertificateRequests, events, renewal time and the certificate actually served. Gateway annotations are another approach when cert-manager's Gateway integration is enabled.

Keep the Secret local to the Gateway unless the implementation supports a cross-namespace reference and the target namespace grants permission. For renewal validate the new serial number and dates from a fresh client connection. Restrict Secret access. Base64 encoding alone provides no confidentiality.

**Reset the manual lab.** Stop forwarding with Ctrl+C. Return to HTTP before removing the Secret. Run in the original shell.

```bash
kubectl apply -f labs/gateway/http.yaml
kubectl -n ckne delete secret site-tls
rm -- "$certdir/tls.key" "$certdir/tls.crt"
rmdir "$certdir"
```

[Gateway TLS](https://gateway-api.sigs.k8s.io/guides/tls/) · [cert-manager](https://cert-manager.io/docs/usage/gateway/)

---

**20 / 26** · Network Security and Policy · [Previous lesson](19-encryption.md) · [Course index](../README.md) · [Next lesson](21-identity.md)
