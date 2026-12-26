"""Version-aware projection adapted from the read-only delivery board."""
import re
from datetime import datetime, timezone

SHA_RE = re.compile(r"[0-9a-fA-F]{40}")
ROUTE = ("development_self_test", "initial_review", "technical_review", "owner_approval", "merge")
REWORK_EVIDENCE_KINDS = frozenset(ROUTE)


def _parse_timestamp(value):
    if not isinstance(value, str):
        return None
    value = value.strip()
    value = re.sub(r"(?i)\s+CST$", "+08:00", value)
    value = re.sub(r"(?i)\s+UTC$", "+00:00", value)
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass
    try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is not None:
                parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
            return parsed
    except ValueError:
        return None


def _overview_flow_timestamp(event):
    return _parse_timestamp(event.get("timestamp")) or datetime.min


def _card_rework_status(card):
    """Return ``rework``, ``none`` or ``conflict`` for the card's current version.

    Only evidence tied to the card's current candidate SHA can prove a still
    valid rework. An earlier rejection of an older candidate, a rejection later
    superseded by a passing conclusion on the same candidate, or a push failure
    alone never establishes a revision. Ambiguous ordering is surfaced as a
    conflict instead of being silently treated as rework or ignored.
    """
    if card.get("state") == "changes_requested":
        return "rework"
    candidate = card.get("current_candidate_sha")
    if not isinstance(candidate, str) or not SHA_RE.fullmatch(candidate.strip()):
        return "none"
    candidate = candidate.strip().lower()
    progress = (card.get("lifecycle") or {}).get("inferred_progress") or {}
    rejections = []
    passes = []
    for event in progress.get("evidence", []):
        if not isinstance(event, dict):
            continue
        if event.get("candidate_sha") != candidate:
            continue
        if event.get("kind") not in REWORK_EVIDENCE_KINDS:
            continue
        status = event.get("status")
        if status in ("changes_requested", "failed"):
            rejections.append(event)
        elif status == "accepted":
            passes.append(event)
    if not rejections:
        return "none"
    if not passes:
        return "rework"
    rejection_stamps = [_parse_timestamp(event.get("timestamp")) for event in rejections]
    pass_stamps = [_parse_timestamp(event.get("timestamp")) for event in passes]
    if any(stamp is None for stamp in rejection_stamps + pass_stamps):
        return "conflict"
    latest_rejection = max(rejection_stamps)
    latest_pass = max(pass_stamps)
    if latest_rejection > latest_pass:
        return "rework"
    if latest_pass > latest_rejection:
        return "none"
    return "conflict"


def _overview_flow_evidence(card, route):
    progress = (card.get("lifecycle") or {}).get("inferred_progress") or {}
    events = [event for event in progress.get("evidence", []) if isinstance(event, dict)]
    candidate = card.get("current_candidate_sha")
    stage_ids = [node_id for node_id in route if node_id in (
        "development_self_test", "initial_review", "technical_review",
        "owner_approval", "merge")]
    current_events = []
    stage_events = {}
    stage_conflict = False
    for event in events:
        kind = event.get("kind")
        if candidate and event.get("candidate_sha") == candidate:
            current_events.append(event)
        if not candidate or event.get("candidate_sha") != candidate:
            continue
        if kind == "review":
            kind = "initial_review"
        if kind not in stage_ids:
            continue
        stage_events.setdefault(kind, []).append(event)
    latest_stage_events = {}
    for stage_id, rows in stage_events.items():
        latest_timestamp = max(_overview_flow_timestamp(event) for event in rows)
        latest_rows = [event for event in rows
                       if _overview_flow_timestamp(event) == latest_timestamp]
        if len({event.get("status") for event in latest_rows}) > 1:
            stage_conflict = True
        else:
            latest_stage_events[stage_id] = latest_rows[-1]
    evidenced_nodes = []
    if any(event.get("kind") == "dispatch" and event.get("status") == "recorded"
           for event in events):
        evidenced_nodes.append("dispatch")
    evidenced_nodes.extend(stage_id for stage_id in stage_ids
                           if (latest_stage_events.get(stage_id) or {}).get("status") == "accepted")
    dated = [event for event in current_events
             if _overview_flow_timestamp(event) != datetime.min]
    if dated:
        latest_evidence = max(enumerate(dated), key=lambda row: (
            _overview_flow_timestamp(row[1]), row[0]))[1]
    elif candidate:
        latest_evidence = None
    else:
        latest_evidence = progress.get("latest_work")
    merges = [event for event in current_events
              if event.get("kind") == "merge" and event.get("status") == "accepted"]
    merged_at = max((_overview_flow_timestamp(event) for event in merges), default=datetime.min)
    return {
        "current_events": current_events,
        "stage_events": latest_stage_events,
        "stage_ids": stage_ids,
        "stage_conflict": stage_conflict,
        "evidenced_nodes": evidenced_nodes,
        "latest_evidence": latest_evidence,
        "merged_at": merged_at,
        "all_events": events,
    }


def project_card(card):
    """Show the first unmet gate. Old approvals never authorize a new revision."""
    evidence = _overview_flow_evidence(card, ROUTE)
    latest = evidence["stage_events"]
    revision = _card_rework_status(card)
    passed = [stage for stage in ROUTE if latest.get(stage, {}).get("status") == "accepted"]
    gate = next((i for i, stage in enumerate(ROUTE) if stage not in passed), len(ROUTE))
    if evidence["stage_conflict"] or revision == "conflict":
        return 0, "待核对", "核对同一时间的冲突回执"
    if revision == "rework":
        return 0, "退修", "修订后重新提交"
    if passed != list(ROUTE[:gate]):
        return 0, "待核对", "查明缺失的上游回执"
    return gate, ("已交付" if gate == len(ROUTE) else "在途"), (
        "开发自测", "初审范围", "核对技术证据", "确认交付", "等待合并回执", "查看交付记录"
    )[gate]
