"""Static checks for the CKNE notes. No Kubernetes access required."""
import csv
import json
import re
import subprocess
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]


def content(path):
    return (ROOT / path).read_text(encoding="utf-8")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def bash(source):
    subprocess.run(["bash", "-n"], input=source, text=True, check=True)


def verify():
    lessons = sorted(ROOT.glob("notes/*.md"))
    need([p.name[:2] for p in lessons] == [f"{i:02}" for i in range(1, 27)], "Lesson series")
    crosswalk = content("CURRICULUM.md")
    need(len(re.findall(r"^\| \d\d ·", crosswalk, re.M)) == 22, "Competencies")
    for lesson in lessons:
        need(lesson.name in crosswalk and lesson.name in content("README.md"), lesson.name)
    count, links = 0, 0
    for path in ROOT.rglob("*.md"):
        body = content(path)
        need(body.count("```") % 2 == 0, path)
        for url in re.findall(r"\]\(([^)]+)\)", body):
            if url.startswith(("https://", "http://", "#")):
                continue
            target = (path.parent / url.split("#")[0]).resolve()
            need(target.is_relative_to(ROOT) and target.is_file(), f"{path.name} -> {url}")
            links += 1
        for script in re.findall(r"```bash\n(.*?)\n```", body, re.S):
            bash(script)
            count += 1
    bash(content("labs/check.sh"))
    manifests = {}
    for path in ROOT.rglob("*.yaml"):
        objects = list(yaml.safe_load_all(content(path)))
        for obj in objects:
            need(obj["apiVersion"] and obj["kind"], path)
            if obj["kind"] != "Cluster":
                need(obj["metadata"]["name"], path)
            if obj["kind"] == "NetworkAttachmentDefinition":
                need(json.loads(obj["spec"]["config"])["ipam"]["type"] == "whereabouts", path)
        manifests[path.relative_to(ROOT).as_posix()] = objects
    base = manifests["labs/base.yaml"]
    _, _, deploy, service, reader, visitor = base
    tmpl = deploy["spec"]["template"]
    need(service["spec"]["selector"] == tmpl["metadata"]["labels"], "Service selector")
    web = tmpl["spec"]["containers"][0]
    port = service["spec"]["ports"][0]
    need(web["ports"][0]["name"] == port["targetPort"] == web["readinessProbe"]["httpGet"]["port"], "Port name")
    route = manifests["labs/gateway/http.yaml"][2]["spec"]
    target = route["rules"][0]["backendRefs"][0]
    need(target["port"] == port["port"] and target["name"] == service["metadata"]["name"], "Route target")
    tls = manifests["labs/gateway/https.yaml"][0]["spec"]["listeners"][1]
    cert = manifests["labs/gateway/certificate.yaml"][0]["spec"]
    need(tls["tls"]["certificateRefs"][0]["name"] == cert["secretName"], "TLS secret reference")
    need(tls["hostname"] in cert["dnsNames"] == route["hostnames"], "TLS host")
    allow = manifests["labs/policy/02-reader.yaml"][0]["spec"]["ingress"][0]
    labels = allow["from"][0]["podSelector"]["matchLabels"]
    need(reader["metadata"]["labels"] == labels != visitor["metadata"]["labels"], "Client labels")
    need(allow["ports"][0]["port"] == web["ports"][0]["containerPort"], "Policy port")
    questions = re.findall(r"^\| (\d+) \| (\d+) \| (\d+) \|", content("practice/mock.md"), re.M)
    points = [int(row[2]) for row in questions]
    need(len(points) == 16 and sum(int(row[1]) for row in questions) == 110, "Timing")
    need([sum(points[i:j]) for i, j in [(0,4),(4,8),(8,12),(12,15),(15,16)]] == [15,25,20,25,15], "Weights")
    spans = list(csv.DictReader(content("practice/spans.csv").splitlines()))
    need([int(s["end_ms"])-int(s["start_ms"]) for s in spans if s["span"] == "queue"] == [65,2020], "Queue times")
    data = csv.DictReader(content("practice/windows.csv").splitlines())
    need([int(r["timeouts"])/int(r["calls"]) for r in data if r["route"] == "/chat"] == [0.005,0.1,0.01], "Ratios")
    print(f"PASS · {len(lessons)} lessons, 22 objectives, {links} relative links, {count} Bash blocks")
    print(f"PASS · {len(manifests)} YAML files, {sum(map(len, manifests.values()))} objects and lab references")
    print("PASS · Practice times, points by domain, incident calculations")


if __name__ == "__main__":
    verify()
