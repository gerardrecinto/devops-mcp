"""Tool descriptions shown to the model and to registries like Glama.

One place so the live and sample-data versions of a tool read the same, and so
a tool never advertises "(demo mode)" when the server is not in demo mode.
"""

from __future__ import annotations

_ERR = "On failure returns JSON with error, message and hint."
_RO = "Read-only: changes nothing."


def _d(what: str, use: str, args: str, returns: str, extra: str = _RO) -> str:
    return f"{what}\n\nUse when: {use}\n\nArgs:\n{args}\n\nReturns: {returns} {_ERR}\n{extra}"


DESCRIPTIONS: dict[str, str] = {
    "devops_mcp_health": (
        "Show which integrations (Kubernetes, Jenkins, AWS and so on) have local configuration, "
        "whether sample data and writes are switched on, and the next step to take.\n\n"
        "Use when: a tool says it is not configured, or at the start of a session to see what you can ask about. "
        "Checks environment variables and files only, makes no network calls and does not test credentials.\n\n"
        "Args: none.\n\nReturns: JSON with configured, not_configured, demo_mode, writes_enabled and next_step.\n"
        + _RO
    ),
    "incident_timeline": _d(
        "Build one ordered timeline of changes, CI failures, cluster warnings and ServiceNow incidents, "
        "and list the changes that landed shortly before the first failure as suspects.",
        "someone asks what changed before an alert or outage. Correlation is by time only, so treat suspects as leads, not causes.",
        "  hours: how far back to look, default 6.\n"
        "  namespace: Kubernetes namespace to include warning events from. Omit to skip Kubernetes.\n"
        "  owner, repo: GitHub owner and repository to include failed Actions runs from. Omit to skip GitHub.\n"
        "  job_name: Jenkins job to include failed builds from. Omit to skip Jenkins.\n"
        "  ServiceNow is always queried.",
        "JSON with a time-ordered events list and a suspects list.",
    ),
    "k8s_get_failing_pods": _d(
        "List pods that are not Running or Succeeded (CrashLoopBackOff, Pending, Error, ImagePullBackOff).",
        "a deployment is stuck or an alert names a namespace and you need to know which pods are unhealthy. Start here, then use k8s_describe_pod or k8s_pod_logs on a pod from the result.",
        '  namespace: Kubernetes namespace, default "default".',
        "JSON list of pods with namespace, name, status, restarts and message.",
    ),
    "k8s_pod_logs": _d(
        "Fetch the most recent log lines from one pod.",
        "you have a pod name (from k8s_get_failing_pods) and need the error it is logging. Output is capped at 256 KiB and says so when cut.",
        '  pod_name: exact pod name.\n  namespace: default "default".\n  tail_lines: number of last lines, default 100.',
        "the log text.",
    ),
    "k8s_describe_pod": _d(
        "Describe one pod: phase, container states and restart counts, and its recent events.",
        "logs are empty or you need the reason a pod will not start (OOMKilled, failed probe, scheduling, image pull).",
        '  pod_name: exact pod name.\n  namespace: default "default".',
        "JSON with pod status, containers and events.",
    ),
    "k8s_get_events": _d(
        "List Kubernetes events in a namespace, optionally narrowed with a field selector.",
        "you want cluster-level signals (OOMKilling, FailedScheduling, BackOff) rather than one pod's view.",
        '  namespace: default "default".\n  field_selector: optional Kubernetes selector such as type=Warning or involvedObject.name=api-0.',
        "JSON list of events.",
    ),
    "k8s_get_deployment_status": _d(
        "Get rollout status of one deployment: desired, ready, updated and available replicas, strategy and conditions.",
        "a rollout looks stuck or you need to know whether a deploy finished.",
        '  deployment_name: exact deployment name.\n  namespace: default "default".',
        "JSON with replica counts and conditions.",
    ),
    "k8s_get_velero_backup_status": _d(
        "Report Velero backup health from the Backup and Schedule resources: last successful backup "
        "and its age per schedule (or namespace set for one-off backups), plus failed and partially failed backups.",
        "someone asks whether the cluster is backed up, or before a risky change or restore. Never creates, "
        "deletes or restores anything, and does not prove a backup can be restored.",
        '  velero_namespace: namespace Velero is installed in, default "velero".\n'
        "  max_age_hours: a last success older than this is stale, default 26. Raise it for weekly schedules.",
        "JSON with status (healthy, attention or no_backups) and one entry per group.",
    ),
    "jenkins_get_build_status": _d(
        "Get the result, duration and timestamp of one Jenkins build.",
        "a pipeline is red or slow and you need the outcome of a specific build.",
        "  job_name: job name, or folder/job for folder jobs.\n  build_number: build number. 0 (default) means the last completed build.",
        "JSON with the build result and timing.",
    ),
    "jenkins_get_build_log": _d(
        "Fetch the end of the console log for one Jenkins build.",
        "a build failed and you need the error line. Get the build number from jenkins_get_build_status or jenkins_list_failing_jobs.",
        "  job_name: job name, or folder/job for folder jobs.\n  build_number: 0 (default) means the last completed build.\n  tail_lines: number of last lines, default 50.",
        "the console log text.",
    ),
    "jenkins_list_failing_jobs": _d(
        "List Jenkins jobs whose last build failed.",
        "you want a quick picture of what is red across Jenkins.",
        '  view: Jenkins view name to look in, default "All".',
        "JSON list of failing jobs.",
    ),
    "gh_get_workflow_run": _d(
        "Get details of one GitHub Actions workflow run: status, conclusion, branch, commit and created time.",
        "you have a run id (from gh_list_failed_runs) and need to know what it ran and how it ended.",
        "  owner: GitHub user or organization.\n  repo: repository name.\n  run_id: numeric workflow run id.",
        "JSON with run details.",
    ),
    "gh_list_failed_runs": _d(
        "List recent failed GitHub Actions workflow runs for a repository.",
        "CI is red and you need the failing runs and the commits behind them.",
        "  owner: GitHub user or organization.\n  repo: repository name.\n  workflow_id: optional workflow file name or id to narrow the list.\n  limit: maximum runs to return, default 10.",
        "JSON list of failed runs with id, name, branch, commit, created_at and url.",
    ),
    "gl_get_pipeline": _d(
        "Get one GitLab CI pipeline: status, ref and commit.",
        "you have a pipeline id (from gl_list_failed_pipelines) and need its outcome.",
        "  project: project path such as group/app, or its numeric id.\n  pipeline_id: numeric pipeline id.",
        "JSON with pipeline details.",
    ),
    "gl_list_failed_pipelines": _d(
        "List recent failed GitLab CI pipelines for a project.",
        "GitLab CI is red and you need the failing pipelines and their commits.",
        "  project: project path such as group/app, or its numeric id.\n  limit: maximum pipelines to return, default 10.",
        "JSON list of failed pipelines.",
    ),
    "aws_get_cloudwatch_logs": _d(
        "Fetch recent CloudWatch Logs events from a log group, optionally filtered.",
        "an AWS service is failing and you need its log lines from the last few minutes.",
        "  log_group: log group name.\n  log_stream: optional stream name or prefix.\n  minutes: how far back, default 30.\n  filter_pattern: optional CloudWatch filter pattern such as ERROR.",
        "JSON list of log events.",
    ),
    "aws_get_metric": _d(
        "Get CloudWatch metric statistics over a recent window.",
        "you need a number over time (CPU, latency, error count) for an AWS resource.",
        "  namespace: CloudWatch namespace such as AWS/EC2.\n  metric_name: metric such as CPUUtilization.\n  dimensions: optional, format Key1=Value1,Key2=Value2.\n  minutes: how far back, default 60.\n  stat: statistic, default Average.",
        "JSON list of datapoints.",
    ),
    "aws_describe_s3_bucket": _d(
        "Describe an S3 bucket: region, versioning state and number of lifecycle rules.",
        "you need to check how a bucket is set up. Does not read or list objects.",
        "  bucket_name: S3 bucket name.",
        "JSON with region, versioning and lifecycle rule count.",
    ),
    "aws_get_ecs_service_status": _d(
        "Get an ECS service's desired, running and pending task counts and deployment status.",
        "an ECS service is not reaching its desired count or a deploy looks stuck.",
        "  cluster: ECS cluster name.\n  service: ECS service name.",
        "JSON with task counts and deployments.",
    ),
    "azure_get_monitor_logs": _d(
        "Run a KQL query against an Azure Log Analytics workspace.",
        "you need log or trace rows from Azure. Needs the azure extra installed.",
        "  workspace_id: Log Analytics workspace id.\n  query: KQL query text.\n  hours: how far back, default 1.",
        "JSON rows from the query.",
    ),
    "azure_get_metric": _d(
        "Get an Azure Monitor metric for any resource (VM, App Service, AKS and others).",
        "you need a number over time for an Azure resource.",
        "  resource_uri: full ARM resource id.\n  metric_name: metric such as Percentage CPU.\n  minutes: how far back, default 60.\n  aggregation: Average, Maximum and so on, default Average.",
        "JSON list of datapoints.",
    ),
    "azure_get_aks_node_status": _d(
        "Get AKS cluster provisioning state and agent pool node counts.",
        "an AKS cluster looks unhealthy or is mid-upgrade.",
        "  resource_group: Azure resource group.\n  cluster_name: AKS cluster name.",
        "JSON with cluster state and agent pools.",
    ),
    "azure_get_resource_health": _d(
        "Get Azure Resource Health availability status for any ARM resource.",
        "you need to know whether Azure itself reports a resource as unavailable or degraded.",
        "  resource_uri: full ARM resource id.",
        "JSON with availability state and summary.",
    ),
    "gcp_get_logs": _d(
        "Query Cloud Logging with a log filter expression.",
        "you need log entries from a GCP service. Needs the gcp extra installed.",
        "  filter_str: Cloud Logging filter such as severity>=ERROR.\n  hours: how far back, default 1.\n  project: GCP project id. Defaults to the configured project.",
        "JSON list of log entries.",
    ),
    "gcp_get_metric": _d(
        "Query a Cloud Monitoring metric over a recent window.",
        "you need a number over time for a GCP resource.",
        "  metric_type: such as compute.googleapis.com/instance/cpu/utilization.\n  minutes: how far back, default 60.\n  project: GCP project id. Defaults to the configured project.",
        "JSON list of datapoints.",
    ),
    "gcp_get_gke_cluster_status": _d(
        "Get GKE cluster status: node pool counts and Kubernetes version.",
        "a GKE cluster looks unhealthy or is mid-upgrade.",
        "  cluster_name: GKE cluster name.\n  location: zone or region of the cluster.\n  project: GCP project id. Defaults to the configured project.",
        "JSON with cluster status and node pools.",
    ),
    "gcp_get_cloud_run_status": _d(
        "Get Cloud Run service revision status and traffic split.",
        "a Cloud Run deploy looks wrong or traffic is not on the revision you expect.",
        "  service_name: Cloud Run service name.\n  region: region of the service.\n  project: GCP project id. Defaults to the configured project.",
        "JSON with revisions and traffic.",
    ),
    "snow_list_incidents": _d(
        "List ServiceNow incidents by state, optionally for one assignee.",
        "you want to know what incidents are open or who has them.",
        '  state: incident state, default "open".\n  limit: maximum incidents, default 10.\n  assigned_to: optional user name to filter by.',
        "JSON list of incidents.",
    ),
    "snow_get_incident": _d(
        "Get one ServiceNow incident by number.",
        "you have an incident number such as INC0012345 and need its details.",
        "  number: incident number.",
        "JSON with the incident record.",
    ),
    "snow_get_change_requests": _d(
        "List ServiceNow change requests by state.",
        "you want to know what changes are scheduled or just landed, for example to explain an outage.",
        "  state: scheduled (default), implement, review or closed.\n  limit: maximum records, default 10.",
        "JSON list of change requests.",
    ),
    "slack_get_channel_history": _d(
        "Fetch recent messages from a Slack channel.",
        "you want the conversation around an incident. Needs a Slack bot token.",
        "  channel: channel id or name.\n  hours: how far back, default 1.",
        "JSON list of messages with user, time and text.",
    ),
    "slack_search_messages": _d(
        "Search Slack messages across channels.",
        "you want to find earlier discussion of an error or service. Needs the search:read scope.",
        "  query: Slack search query.\n  count: maximum results, default 10.",
        "JSON list of matching messages.",
    ),
    "slack_post_message": (
        "Post a message to a Slack channel or user.\n\n"
        "Use when: you have already read real data and want to alert people. Refused unless DEVOPS_MCP_ENABLE_WRITES=1 is set. "
        "This is the only Slack tool that writes, and it cannot be undone from here. With DEVOPS_MCP_ORDER set it is also refused until a real read has succeeded in this session.\n\n"
        "Args:\n  channel: channel id or name, or a user id.\n  text: message text.\n\n"
        f"Returns: JSON with ok, ts and channel. {_ERR}"
    ),
    "teams_get_channel_messages": _d(
        "Fetch recent messages from a Microsoft Teams channel through Microsoft Graph.",
        "you want the conversation around an incident. Needs Graph credentials.",
        "  team_id: Teams team id.\n  channel_id: channel id.\n  hours: how far back, default 1.",
        "JSON list of messages.",
    ),
    "teams_list_channels": _d(
        "List the channels in a Microsoft Teams team.",
        "you need a channel id for teams_get_channel_messages.",
        "  team_id: Teams team id.",
        "JSON list of channels with id and name.",
    ),
    "teams_post_message": (
        "Post an alert card to a Teams channel through an incoming webhook.\n\n"
        "Use when: you have already read real data and want to alert people. Refused unless DEVOPS_MCP_ENABLE_WRITES=1 is set. "
        "This is the only Teams tool that writes, and it cannot be undone from here. With DEVOPS_MCP_ORDER set it is also refused until a real read has succeeded in this session.\n\n"
        "Args:\n  title: card title.\n  text: card body.\n  color: accent color as a hex string, default 0076D7.\n  webhook_url: optional webhook; defaults to TEAMS_WEBHOOK_URL.\n\n"
        f"Returns: JSON with the post result. {_ERR}"
    ),
}

WRITE_TOOLS = frozenset({"slack_post_message", "teams_post_message"})
