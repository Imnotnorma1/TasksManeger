import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent

SOURCE = ROOT.parent / "grafana/dashboards/task-manager.json"
DESTINATION = ROOT / "dashboard/task-manager-k8s.json"

dashboard = json.loads(SOURCE.read_text(encoding="utf-8"))

dashboard["uid"] = "task-manager-k8s"
dashboard["title"] = "Task Manager — Kubernetes"
dashboard["version"] = 1
dashboard["refresh"] = "30s"
dashboard["time"] = {"from": "now-15m", "to": "now"}
dashboard["tags"] = ["task-manager", "kubernetes"]

backend = 'namespace="task-manager",service="backend"'

api = (
    backend
    + ',handler=~"/api/.*",handler!="/api/info"'
)

requests = f'sum(rate(http_requests_total{{{api}}}[5m]))'

duration_sum = (
    f'sum(rate(http_request_duration_seconds_sum{{{api}}}[5m]))'
)

duration_count = (
    f'sum(rate(http_request_duration_seconds_count{{{api}}}[5m]))'
)

errors = (
    f'sum(rate(http_requests_total'
    f'{{{api},status=~"5.."}}[5m]))'
)

cpu = (
    '100 * (1 - avg by(instance) '
    '(rate(node_cpu_seconds_total{mode="idle"}[5m])))'
)

ram = (
    'max by(instance) (100 * '
    '(1 - node_memory_MemAvailable_bytes '
    '/ node_memory_MemTotal_bytes))'
)

disk = (
    'max by(instance) (100 * '
    '(1 - node_filesystem_avail_bytes{mountpoint="/"} '
    '/ node_filesystem_size_bytes{mountpoint="/"}))'
)

panels = {
    1: (
        "Backend: доступность метрик",
        f"min(up{{{backend}}})",
        "Backend"
    ),
    2: (
        "PostgreSQL: готовность Pod",
        'max(kube_statefulset_status_replicas_ready'
        '{namespace="task-manager",statefulset="db"})',
        "PostgreSQL"
    ),
    3: (
        "Доступные реплики Backend",
        f"sum(up{{{backend}}})",
        "Доступно"
    ),
    4: (
        "Требуемые реплики Backend",
        'max(kube_deployment_spec_replicas'
        '{namespace="task-manager",deployment="backend"})',
        "Требуется"
    ),
    5: ("CPU: загрузка", cpu, "{{instance}}"),
    6: ("RAM: использование", ram, "{{instance}}"),
    7: ("Диск /: использование", disk, "{{instance}}"),
    8: ("API: запросов в секунду", requests, "Запросы"),
    9: (
        "API: средняя задержка, мс",
        f"(1000 * {duration_sum} / {duration_count}) "
        f"and ({duration_count} > 0)",
        "Задержка"
    ),
    10: (
        "API: ошибки 5xx в секунду",
        f"({errors}) or (0 * ({requests}))",
        "Ошибки 5xx"
    ),
    11: ("CPU: загрузка во времени", cpu, "{{instance}}"),
    12: ("RAM: использование во времени", ram, "{{instance}}"),
    13: ("Диск: использование во времени", disk, "{{instance}}"),
}

for panel in dashboard["panels"]:
    title, expression, legend = panels[panel["id"]]

    panel["title"] = title

    panel["targets"][0].update(
        expr=expression,
        legendFormat=legend
    )

DESTINATION.parent.mkdir(parents=True, exist_ok=True)

DESTINATION.write_text(
    json.dumps(dashboard, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)

print(f"Dashboard generated: {DESTINATION}")