"""Shared helpers and fixtures for the common form tree regression suite."""

from __future__ import annotations

import copy
import importlib.util
import json
import re
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import document_authority as AUTHORITY  # noqa: E402
import document_contracts as CONTRACTS  # noqa: E402
from common_document_contract import has_common_envelope, payload_markdown  # noqa: E402
from json_schema_validation import schema_errors  # noqa: E402


def _load_script(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


REGISTRY_CHECK = _load_script(
    "common_form_registry_check", "validate-document-contract-registry.py"
)
MARKDOWN = _load_script("common_form_markdown", "validate-markdown-profiles.py")
LINKS = _load_script("common_form_links", "validate-links-and-owners.py")

FORM_IDS = (
    "requirement",
    "architecture",
    "adr",
    "spec",
    "plan",
    "task",
    "guide",
    "runbook",
    "policy",
    "incident",
    "postmortem",
    "root-readme",
    "stage-readme",
    "service-readme",
    "agents",
    "skill",
    "reference-pack-readme",
    "knowledge-map",
    "vocabulary",
    "prompt",
    "evaluation-task",
    "evaluation-score",
    "evaluation-results",
    "governance-document",
    "governance-role",
    "research",
    "audit",
    "data-reference",
)
# The profiles bound to a role: the clear common roles, then the local roles on
# their source profiles; every other profile carries none.
# A02B: each workspace and product architecture folder has its own local form.
A02B_FORMS = (
    (
        "workspace-environment-spec",
        ("workspace/environment-spec", "common/template-workspace-environment-spec"),
    ),
    (
        "workspace-maintenance-guide",
        ("workspace/maintenance-guide", "common/template-workspace-maintenance-guide"),
    ),
    (
        "workspace-quality-standard",
        ("workspace/quality-standard", "common/template-workspace-quality-standard"),
    ),
    (
        "workspace-process-policy",
        ("workspace/process-policy", "common/template-workspace-process-policy"),
    ),
    (
        "workspace-project",
        ("workspace/project", "common/template-workspace-project"),
    ),
    (
        "workspace-glossary",
        ("workspace/glossary", "common/template-workspace-glossary"),
    ),
    (
        "workspace-architecture-description",
        (
            "workspace/architecture-description",
            "common/template-workspace-architecture-description",
        ),
    ),
    (
        "workspace-architecture-decision",
        (
            "workspace/architecture-decision",
            "common/template-workspace-architecture-decision",
        ),
    ),
    (
        "product-architecture-description",
        (
            "product/architecture-description",
            "common/template-product-architecture-description",
        ),
    ),
    (
        "product-architecture-decision",
        (
            "product/architecture-decision",
            "common/template-product-architecture-decision",
        ),
    ),
)
A02B_TEMPLATES = tuple(ids[1] for _, ids in A02B_FORMS)
ROLE_BINDINGS = {
    **{ids[0]: role for role, ids in A02B_FORMS},
    "sdlc/requirement": "requirement",
    "sdlc/spec": "spec",
    "sdlc/plan": "plan",
    "sdlc/task": "task",
    "operation/guide": "guide",
    "operation/runbook": "runbook",
    "operation/incident": "incident",
    "operation/postmortem": "postmortem",
    "governance/rule": "policy",
    "operation/policy": "policy",
    "common/folder-agents-guide": "agents",
    "governance/skill": "skill",
    "common/native-skill-package": "skill",
    "reference/research-pack": "reference-pack-readme",
    "reference/audit-pack": "reference-pack-readme",
    "reference/data-pack": "reference-pack-readme",
    "common/readme-repository": "root-readme",
    "common/readme-stage-index": "stage-readme",
    "common/readme-collection-index": "stage-readme",
    "common/readme-implementation": "service-readme",
    "common/readme-runtime-governance": "service-readme",
    "reference/audit": "audit",
    "reference/research": "research",
    "reference/data": "data-reference",
    "governance/provider": "governance-document",
    "governance/role": "governance-role",
    "governance/knowledge": "knowledge-map",
    "governance/vocabulary": "vocabulary",
    "governance/prompt": "prompt",
    "evaluation/task": "evaluation-task",
    "evaluation/score": "evaluation-score",
    "evaluation/results": "evaluation-results",
    "common/provider-native-metadata": "provider-native",
    "common/provider-native-command": "provider-native",
    "common/codex-agent-binding": "provider-native",
}
# The three templates of the role without a form carry a definition and no table.
LOCAL_TABLES = {
    "common/template-exception-provider-native-metadata": [],
    "common/template-exception-provider-native-command": [],
    "common/template-exception-provider-native-codex": [],
}
LOCAL_TEMPLATES = tuple(LOCAL_TABLES)
# A source profile inherits the tables of the template that names it.
LOCAL_SOURCES = {
    "common/template-exception-provider-native-metadata": "common/provider-native-metadata",
    "common/template-exception-provider-native-command": "common/provider-native-command",
    "common/template-exception-provider-native-codex": "common/codex-agent-binding",
}
LOCAL_PROFILE_TABLES = {
    **LOCAL_TABLES,
    **{source: LOCAL_TABLES[twin] for twin, source in LOCAL_SOURCES.items()},
}
GUIDE = ("operation/guide", "common/template-operation-guide")
GUIDE_TREE = (
    ("Purpose", ("Audience", "Outcome")),
    ("Prerequisites", ("Environment", "Authority")),
    ("Procedure", ("Steps", "Expected Results")),
    ("Troubleshooting", ("Symptoms", "Next Action")),
)
RUNBOOK = ("operation/runbook", "common/template-operation-runbook")
RUNBOOK_TREE = (
    ("Trigger and Scope", ("Trigger", "Targets")),
    ("Preflight", ("Authority", "Environment")),
    ("Procedure", ("Steps", "Stop Conditions")),
    ("Verification", ("Expected Results", "Unverified Conditions")),
    ("Escalation", ("Next Owner", "Recovery or Forward Repair")),
)
RUNBOOK_EXTENSIONS = [
    {
        "id": "runbook-recovery-procedures",
        "kind": "local_h3",
        "condition": (
            "a runbook holds recovery or remediation procedures that are not an "
            "undo of its steps"
        ),
        "owner": "platform",
        "verification": "the form tree check",
        "review": "when the Runbook form version changes",
        "removal": (
            "when the common Runbook form gains an H3 for non-rollback recovery"
        ),
        "authority_ref": "WS-ADR-0013",
        "parent_id": "runbook.escalation",
        "title": "Recovery Procedures",
    },
    {
        "id": "runbook-lifecycle-traceability",
        "kind": "local_h3",
        "condition": (
            "a runbook in a status the body contract enforces (draft, in-review, "
            "active, deprecated) states its promoted owner or an N/A reason"
        ),
        "owner": "platform",
        "verification": "the body-contract check",
        "review": "when the Runbook form version changes",
        "removal": "when runbook lineage has another registered owner",
        "authority_ref": "WS-ADR-0013",
        "parent_id": "runbook.verification",
        "title": "Lifecycle Traceability",
    },
]
# The core step table of the runbook, guide and their operations peers.
CORE_STEP_COLUMNS = ("Step", "Action", "Expected Result", "On Failure")
CORE_ACTION_COLUMNS = ("Action", "Owner", "Condition", "Evidence")
RUNBOOK_TABLE_KEYS = {
    "Steps": ("runbook.procedure", CORE_STEP_COLUMNS, 0, "Step"),
    "Lifecycle Traceability": (
        "runbook-lifecycle-traceability",
        ("Promoted owner", "Trigger or control", "Evidence or recovery owner"),
        1,
        "Promoted owner",
    ),
}
INCIDENT = ("operation/incident", "common/template-operation-incident")
INCIDENT_TREE = (
    ("Impact", ("Affected Users", "Observed Scope")),
    ("Response", ("Timeline", "Actions")),
    ("Resolution", ("Verified State", "Remaining Work")),
)
POSTMORTEM = ("operation/postmortem", "common/template-operation-postmortem")
POSTMORTEM_TREE = (
    ("Facts", ("Timeline", "Impact")),
    ("Causes", ("Contributing Factors", "Uncertainty")),
    ("Actions", ("Prevention", "Owners and Checks")),
)
ROOT_FORM = ("common/readme-repository", "common/template-readme-repository")
ROOT_FORM_TREE = (
    ("Purpose", ("Audience", "Outcome")),
    ("Getting Started", ("Prerequisites", "First Use")),
    ("Repository Map", ("Current Paths", "Owners")),
    ("Support", ("Help", "Related Documentation")),
)
# The index tables are the core paths tables of their H2.
ROOT_TABLE_KEYS = {
    "Directory Index": (
        "root-readme.map",
        ("Path", "Purpose"),
        0,
        "Path",
    ),
}
STAGE_FORM = (
    "common/readme-stage-index",
    "common/template-readme-stage-index",
    "common/readme-collection-index",
    "common/template-readme-collection-index",
)
STAGE_FORM_TREE = (
    ("Responsibility", ("Purpose", "Excluded Responsibilities")),
    ("Current Contents", ("Paths", "Owners")),
    ("Usage", ("Entry Points", "Checks")),
)
STAGE_TABLE_KEYS = {
    "Index": (
        "stage-readme.contents",
        ("Path", "Purpose"),
        0,
        "Path",
    ),
}
SERVICE_FORM = (
    "common/readme-implementation",
    "common/template-readme-implementation",
    "common/readme-runtime-governance",
    "common/template-readme-runtime-governance",
)
SERVICE_FORM_TREE = (
    ("Service", ("Purpose", "Interfaces")),
    ("Usage", ("Prerequisites", "Selected Start")),
    ("Checks", ("Readiness", "Failure Handling")),
)
SERVICE_TABLE_KEYS = {
    "External Interfaces": (
        "service-readme.service",
        ("Interface", "Producer", "Consumer", "Contract", "Failure"),
        0,
        "Interface",
    ),
    "Commands": (
        "service-readme.checks.1",
        ("Command", "Output"),
        0,
        "Command",
    ),
}
POLICY_GOVERNANCE = ("governance/rule", "common/template-governance-rule")
POLICY_OPERATIONS = ("operation/policy", "common/template-operation-policy")
POLICY_TREE = (
    ("Purpose and Scope", ("Objective", "Applies To")),
    ("Rules", ("Requirements", "Exceptions")),
    ("Enforcement", ("Mechanisms", "Limits")),
    ("Ownership", ("Owner", "Review Triggers")),
)
POLICY_EXTENSION = {
    "id": "policy-lifecycle-traceability",
    "kind": "local_h3",
    "condition": (
        "a policy in a status the body contract enforces (draft, in-review, "
        "active, deprecated) states its promoted owner or an N/A reason"
    ),
    "owner": "platform",
    "verification": "the body-contract check",
    "review": "when the Policy form version changes",
    "removal": "when policy lineage has another registered owner",
    "authority_ref": "WS-ADR-0013",
    "parent_id": "policy.ownership",
    "title": "Lifecycle Traceability",
}
# The core Rules table and the local Rule Levels table keyed by Rule ID,
# whose Status stays the one optional extension.
POLICY_RULES_COLUMNS = (
    "Rule ID",
    "Condition",
    "Requirement",
    "Enforcement",
    "Evidence",
)
POLICY_RULES_OPTIONAL = ("Status",)
POLICY_RULES_TABLE = ("policy.rules", POLICY_RULES_COLUMNS, 0, "Rule ID")
POLICY_LEVELS_TABLE = (
    "policy.rules.1",
    ("Rule ID", "Level", *POLICY_RULES_OPTIONAL),
    0,
    "Rule ID",
)
AGENTS = ("common/folder-agents-guide", "common/template-agents-guide")
# The agent-instructions core tree; the core has no table.
AGENTS_TREE = (
    ("Scope", ("Allowed Scope", "Instruction Precedence")),
    ("Workflow", ("Intake", "Execution")),
    ("Boundaries", ("Authority", "Secrets and External Effects")),
    ("Verification", ("Checks", "Reporting")),
)
AGENTS_TABLE_KEYS: dict = {}
SKILL_GOVERNANCE = ("governance/skill", "common/template-governance-skill")
SKILL_NATIVE = ("common/native-skill-package", "common/template-native-skill")
SKILL_TREE = (
    ("Trigger", ("When to Use", "When Not to Use")),
    ("Procedure", ("Steps", "Failure Handling")),
    ("Outputs", ("Artifacts", "Handoff")),
    ("Verification", ("Checks", "Limits")),
)
SKILL_EXTENSION = {
    "id": "skill-authority-boundary",
    "kind": "local_h3",
    "condition": (
        "a workflow that applies existing policy and states its own authority boundary"
    ),
    "owner": "platform",
    "verification": "the form tree check",
    "review": "when the Skill form version changes",
    "removal": "when the common Skill form gains an authority H3",
    "authority_ref": "WS-ADR-0013",
    "parent_id": "skill.trigger",
    "title": "Authority Boundary",
}
SKILL_TABLE_KEYS = {
    "Steps": ("skill.procedure.1", ("Step", "Input", "Output"), 0, "Step")
}
PACK_FORM = (
    "reference/research-pack",
    "common/template-readme-research-pack",
    "reference/audit-pack",
    "common/template-readme-audit-pack",
    "reference/data-pack",
    "common/template-readme-data-pack",
)
PACK_FORM_TREE = (
    ("Overview", ()),
    ("Scope", ()),
    ("Pack Contract", ()),
    ("Method", ()),
    ("Structure", ()),
    ("Pack Index", ()),
    ("Usage", ()),
    ("Refresh and Succession", ()),
    ("Review and Closure", ()),
    ("Refresh and Retention", ()),
    ("Evidence Boundary", ()),
    ("Related Documents", ()),
)
PACK_NOT_REQUIRED = (
    "Method",
    "Refresh and Succession",
    "Review and Closure",
    "Refresh and Retention",
)
PACK_CLOSURES = dict(zip(PACK_FORM[::2], PACK_NOT_REQUIRED[1:]))
PACK_EXTENSIONS = [
    {
        "id": "pack-external-finding-vocabulary",
        "kind": "local_h3",
        "condition": (
            "a research pack that fixes the external finding vocabulary its reports use"
        ),
        "owner": "platform",
        "verification": "the form tree check",
        "review": "when the Reference Pack README form changes",
        "removal": ("when the Reference Pack README form gains a matching section"),
        "authority_ref": "WS-ADR-0013",
        "parent_id": "reference-pack-readme-pack-contract",
        "title": "External Finding Vocabulary",
    },
    {
        "id": "pack-separate-evidence-axes",
        "kind": "local_h3",
        "condition": (
            "a research pack that keeps its evidence axes apart in its reports"
        ),
        "owner": "platform",
        "verification": "the form tree check",
        "review": "when the Reference Pack README form changes",
        "removal": ("when the Reference Pack README form gains a matching section"),
        "authority_ref": "WS-ADR-0013",
        "parent_id": "reference-pack-readme-pack-contract",
        "title": "Separate Evidence Axes",
    },
]
POLICY_GOVERNANCE_TABLE_KEYS = {
    "Rules": POLICY_RULES_TABLE,
    "Rule Levels": POLICY_LEVELS_TABLE,
}
POLICY_OPERATIONS_TABLE_KEYS = {
    "Rules": POLICY_RULES_TABLE,
    "Rule Levels": POLICY_LEVELS_TABLE,
    # W04-CONTENT: the Control Register and Responsibilities H4 tables are local.
    "Control Register": (
        "policy.rules.1",
        ("Control", "Accountable role", "Enforcement surface", "Evidence"),
        0,
        "Control",
    ),
    "Responsibilities": (
        "policy.ownership.1",
        ("Role", "Responsibility", "Escalation owner"),
        0,
        "Role",
    ),
    "Lifecycle Traceability": (
        "policy-lifecycle-traceability",
        ("Promoted owner", "Control owner", "Enforcement surface"),
        1,
        "Promoted owner",
    ),
}
# The Requirement form, its two local H3
# extensions and its tables. The Functional and Quality
# Requirements tables are instances of the core requirement.requirements table
# (Priority required, in the core's lower case), the core requirement.quality
# table is defined and not rendered, and Lifecycle Traceability stays a local
# table of its own.
REQUIREMENT = ("sdlc/requirement", "common/template-sdlc-requirement")
REQUIREMENT_TREE = (
    ("Overview", ("Problem and Outcome", "Stakeholders")),
    ("Scope", ("In Scope", "Constraints and Exclusions")),
    ("Requirements", ("Functional Requirements", "Quality Requirements")),
    ("Traceability", ("Sources", "Verification Links")),
)
REQUIREMENT_EXTENSIONS = [
    {
        "id": "requirement-lifecycle-traceability",
        "kind": "local_h3",
        "condition": (
            "a requirement in a status the body contract enforces (draft, "
            "in-review, approved) maps each member to its acceptance criterion"
        ),
        "owner": "platform",
        "verification": "the body-contract check",
        "review": "when the Requirement form version changes",
        "removal": "when requirement lineage has another registered owner",
        "authority_ref": "WS-ADR-0013",
        "parent_id": "requirement.relations",
        "title": "Lifecycle Traceability",
    },
]
REQUIREMENT_COLUMNS = (
    "Requirement ID",
    "Statement",
    "Rationale",
    "Acceptance",
    "Priority",
)
REQUIREMENT_QUALITY_COLUMNS = (
    "Requirement ID",
    "Attribute",
    "Measure",
    "Unit",
    "Environment",
    "Criterion",
)
REQUIREMENT_TABLE_KEYS = {
    "Requirements": (
        "requirement.requirements",
        REQUIREMENT_COLUMNS,
        1,
        "Requirement ID",
    ),
    "Quality Measures": (
        "requirement.requirements",
        REQUIREMENT_QUALITY_COLUMNS,
        0,
        "Requirement ID",
    ),
    "Lifecycle Traceability": (
        "requirement-lifecycle-traceability",
        ("Requirement ID", "Acceptance criterion"),
        1,
        "Requirement ID",
    ),
}
# The Architecture form, its two local H3
# extensions and its three tables; the description profiles keep their body
# contract and carry no H2 list.
ARCHITECTURE_INTERFACE_COLUMNS = (
    "Interface",
    "Producer",
    "Consumer",
    "Contract",
    "Failure",
)
# The six small local roles, each (source, twin), its H2 tree with no
# H3, and its tables as (name, section id, column keys, minimum rows, identity).
KNOWLEDGE_FORM = (
    "governance/knowledge",
    "common/template-governance-knowledge",
)
KNOWLEDGE_FORM_TREE = (
    ("Overview", ()),
    ("Authority Boundary", ()),
    ("Pointer Index", ()),
    ("Validation and Refresh", ()),
    ("Related Documents", ()),
)
VOCABULARY_FORM = (
    "governance/vocabulary",
    "common/template-governance-vocabulary",
)
VOCABULARY_FORM_TREE = (
    ("Purpose", ()),
    ("Scope", ()),
    ("Normative Language", ()),
    ("Repository Vocabulary", ()),
    ("Local Extensions", ()),
    ("Maintenance", ()),
    ("References", ()),
)
VOCABULARY_TABLES = [
    (
        "Term ID",
        "vocabulary-repository-vocabulary",
        (
            "Term ID",
            "Term",
            "Korean",
            "Definition",
            "Not to Confuse",
            "Policy Owner",
            "Contract Version",
        ),
        0,
        "Term ID",
    )
]
PROMPT_FORM = ("governance/prompt", "common/template-governance-prompt")
PROMPT_FORM_TREE = (
    ("Overview", ()),
    ("Authority Boundary", ()),
    ("Inputs", ()),
    ("Output", ()),
    ("Validation", ()),
    ("Refusal Conditions", ()),
    ("Related Documents", ()),
)
TASK_FORM = ("evaluation/task", "common/template-evaluation-task")
TASK_FORM_TREE = (
    ("Overview", ()),
    ("Declared Trials", ()),
    ("Signals and Criteria", ()),
    ("Human Calibration", ()),
    ("Related Documents", ()),
)
TASK_TABLES = [
    (
        "Field",
        "evaluation-task-overview",
        ("Field", "Declared value"),
        0,
        "Field",
    ),
    (
        "Trial ID",
        "evaluation-task-declared-trials",
        (
            "Trial ID",
            "Baseline output",
            "With-skill output",
            "Pair status",
            "Partial reason",
        ),
        0,
        "Trial ID",
    ),
    (
        "Criterion ID",
        "evaluation-task-signals-and-criteria",
        ("Criterion ID", "Observable signal", "Scoring rule", "Scorer ID"),
        0,
        "Criterion ID",
    ),
]
SCORE_FORM = ("evaluation/score", "common/template-evaluation-score")
SCORE_FORM_TREE = (
    ("Overview", ()),
    ("Trial Evidence", ()),
    ("Criterion Scores", ()),
    ("Human Calibration", ()),
    ("Related Documents", ()),
)
SCORE_TABLES = [
    (
        "Field",
        "evaluation-score-overview",
        ("Field", "Observed value"),
        0,
        "Field",
    ),
    (
        "Trial ID",
        "evaluation-score-trial-evidence",
        (
            "Trial ID",
            "Baseline output and hash",
            "With-skill output and hash",
            "Session references",
            "Evidence status",
        ),
        0,
        "Trial ID",
    ),
    (
        "Trial ID",
        "evaluation-score-criterion-scores",
        (
            "Trial ID",
            "Criterion ID",
            "Baseline observed signal and raw locator",
            "With-skill observed signal and raw locator",
            "Baseline score",
            "With-skill score",
        ),
        0,
        "Criterion ID",
    ),
]
RESULTS_FORM = ("evaluation/results", "common/template-evaluation-results")
RESULTS_FORM_TREE = (
    ("Overview", ()),
    ("Pair Coverage", ()),
    ("Aggregate", ()),
    ("Limitations", ()),
    ("Related Documents", ()),
)
RESULTS_TABLES = [
    (
        "Cycle ID",
        "evaluation-results-pair-coverage",
        (
            "Cycle ID",
            "Trial ID",
            "Declared pairs",
            "Complete pairs",
            "Task",
            "Score",
            "Partial reason",
        ),
        0,
        "Cycle ID",
    ),
    (
        "Scope",
        "evaluation-results-aggregate",
        (
            "Scope",
            "Actual pairs",
            "Criterion ID",
            "Baseline summary",
            "With-skill summary",
            "Calibration reference",
        ),
        0,
        "Criterion ID",
    ),
]
# (form id, title, (source, twin), tree, tables, link-only section title)
SMALL_FORMS = (
    (
        "knowledge-map",
        "Knowledge Map",
        KNOWLEDGE_FORM,
        KNOWLEDGE_FORM_TREE,
        [],
        "Related Documents",
    ),
    (
        "vocabulary",
        "Vocabulary",
        VOCABULARY_FORM,
        VOCABULARY_FORM_TREE,
        VOCABULARY_TABLES,
        "References",
    ),
    ("prompt", "Prompt", PROMPT_FORM, PROMPT_FORM_TREE, [], "Related Documents"),
    (
        "evaluation-task",
        "Evaluation Task",
        TASK_FORM,
        TASK_FORM_TREE,
        TASK_TABLES,
        "Related Documents",
    ),
    (
        "evaluation-score",
        "Evaluation Score",
        SCORE_FORM,
        SCORE_FORM_TREE,
        SCORE_TABLES,
        "Related Documents",
    ),
    (
        "evaluation-results",
        "Evaluation Results",
        RESULTS_FORM,
        RESULTS_FORM_TREE,
        RESULTS_TABLES,
        "Related Documents",
    ),
)
# The governance document (provider note) and governance role forms.
# The role tree holds the eight H3 of the Current Contract; the provider tree none.
GOVERNANCE_ROLE_H3 = (
    "Role",
    "When to Use",
    "Inputs",
    "Outputs",
    "Guardrails",
    "Capability and Evidence",
    "Handoff / Escalation",
    "Postflight",
)
GOVERNANCE_DOCUMENT_FORM = (
    "governance/provider",
    "common/template-governance-provider",
)
GOVERNANCE_ROLE_FORM = ("governance/role", "common/template-governance-role")
GOVERNANCE_DOCUMENT_TREE = (
    ("Overview", ()),
    ("Authority Boundary", ()),
    ("Governance Context", ()),
    ("Current Contract", ()),
    ("Validation and Refresh", ()),
    ("Related Documents", ()),
)
GOVERNANCE_ROLE_TREE = (
    ("Overview", ()),
    ("Authority Boundary", ()),
    ("Governance Context", ()),
    ("Current Contract", GOVERNANCE_ROLE_H3),
    ("Validation and Refresh", ()),
    ("Related Documents", ()),
)
GOVERNANCE_FORMS = (
    (
        "governance-document",
        "Governance Document",
        GOVERNANCE_DOCUMENT_FORM,
        GOVERNANCE_DOCUMENT_TREE,
        [],
        "Related Documents",
    ),
    (
        "governance-role",
        "Governance Role",
        GOVERNANCE_ROLE_FORM,
        GOVERNANCE_ROLE_TREE,
        [],
        "Related Documents",
    ),
)
# The research and audit reports bind their core roles; the eight H2 of the
# former reference-report form are refused.
FORMER_REFERENCE_H2 = (
    "Overview",
    "Reference Type",
    "Authority Boundary",
    "Scope",
    "Definitions / Facts",
    "Sources",
    "Review and Freshness",
    "Related Documents",
)
RESEARCH = ("reference/research", "common/template-reference-research")
RESEARCH_TREE = (
    ("Question and Scope", ("Question", "Scope")),
    ("Sources", ("Primary Sources", "Versions and Dates")),
    ("Analysis", ("Findings", "Alternatives")),
    ("Application and Limits", ("Design Implications", "Unverified Conditions")),
)
RESEARCH_SOURCES = (
    ("Source ID", "source_id", "identifier"),
    ("Source", "url", "reference"),
    ("Version", "version", "string-or-none"),
    ("Checked At", "checked", "timestamp"),
    ("Finding", "finding", "string"),
    ("Application", "application", "string"),
    ("Limits", "limits", "string"),
)
RESEARCH_TABLE_KEYS = {
    "Source ID": (
        "research.sources",
        tuple(label for label, _, _ in RESEARCH_SOURCES),
        0,
        "Source ID",
    ),
    "Claim": (
        "research-claim-source-matrix",
        ("Claim", "Source", "Verification state"),
        0,
        "Claim",
    ),
    "Source": (
        "research.sources.1",
        ("Source", "Grade", "Retrieved", "Relevance"),
        0,
        "Source",
    ),
}
RESEARCH_EXTENSIONS = [
    {
        "id": "research-claim-source-matrix",
        "kind": "local_h3",
        "condition": (
            "a research report that records each claim against its sources in a "
            "Claim-Source Matrix table"
        ),
        "owner": "platform",
        "verification": "the form tree check and the Claim table check",
        "review": "when the Research form changes",
        "removal": (
            "when research.sources carries every claim's source facts and no report "
            "keeps the matrix"
        ),
        "parent_id": "research.analysis",
        "title": "Claim-Source Matrix",
        "authority_ref": "WS-ADR-0013",
    },
]
AUDIT = ("reference/audit", "common/template-reference-audit")
AUDIT_TREE = (
    ("Scope", ("Subject", "Read Coverage")),
    ("Findings", ("Evidence", "Conflicts and Gaps")),
    ("Actions", ("Owners", "Acceptance Conditions")),
)
AUDIT_FINDINGS = (
    ("Finding ID", "finding_id", "identifier"),
    ("Requirement", "requirement", "reference"),
    ("Evidence", "evidence", "reference-list"),
    ("Classification", "classification", "enum"),
    ("Action", "action", "string"),
    ("Owner", "owner", "string"),
    ("Acceptance", "acceptance", "string"),
)
AUDIT_TABLE_KEYS = {
    "Finding ID": (
        "audit.findings",
        tuple(label for label, _, _ in AUDIT_FINDINGS),
        0,
        "Finding ID",
    ),
    "Criterion": ("audit.scope.2", ("Criterion", "In-scope surface"), 0, "Criterion"),
    "Observation": (
        "audit.findings.1",
        ("Observation", "Source and input", "Result"),
        0,
        "Observation",
    ),
    "ID": (
        "audit.findings.2",
        (
            "ID",
            "Finding or gap",
            "Requirement",
            "Fact or hypothesis",
            "Severity",
            "Evidence",
            "Action",
            "Acceptance",
        ),
        0,
        "ID",
    ),
    "Remediation": (
        "audit.actions.1",
        ("Remediation", "Owner", "Due or decision date"),
        0,
        "Remediation",
    ),
}
AUDIT_EXTENSIONS = []
# The data reports bind the data-reference core role. Its template
# carries the core schema table and keeps the former data tables as local tables:
# the producer of a field keyed by Field, the provenance and the generation.
DATA_REFERENCE = ("reference/data", "common/template-reference-data")
DATA_REFERENCE_TREE = (
    ("Purpose", ("Consumers", "Boundaries")),
    ("Provenance", ("Collection", "Versions and Dates")),
    ("Interpretation", ("Schema and Units", "Limits")),
)
DATA_REFERENCE_SCHEMA = (
    ("Field", "field", "identifier"),
    ("Type", "type", "string"),
    ("Unit", "unit", "string-or-none"),
    ("Meaning", "meaning", "string"),
    ("Limits", "limitations", "string"),
)
DATA_REFERENCE_TABLE_KEYS = {
    "Field": (
        "data-reference.interpretation",
        tuple(label for label, _, _ in DATA_REFERENCE_SCHEMA),
        0,
        "Field",
    ),
    "Producer": ("data-reference.provenance.1", ("Field", "Producer"), 0, "Field"),
    "Source": (
        "data-reference.provenance.1",
        ("Source", "Revision or observation", "Derivation"),
        0,
        "Source",
    ),
    "Generation command": (
        "data-reference.provenance.1",
        ("Generation command", "Refresh trigger", "Owner"),
        0,
        "Generation command",
    ),
}
# Every local form in registry order: the six small forms, then the two larger ones.
LOCAL_FORMS = SMALL_FORMS + GOVERNANCE_FORMS


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


LOCAL_LINK_ONLY = {
    "reference-pack-readme": {"reference-pack-readme-related-documents"},
    **{
        form_id: {f"{form_id}-{slug(link)}"}
        for form_id, _, _, _, _, link in LOCAL_FORMS
    },
}
# The research form keeps Primary Sources link-only, as the former reference
# report kept its Sources section (W03-D36).
LOCAL_LINK_ONLY["research"] = {"research.sources.1"}
# The Spec and Plan forms, the
# Spec's local H3 extension and the four tables; the profiles carry no H2 list.
SPEC_FORM = ("sdlc/spec", "common/template-sdlc-spec")
SPEC_FORM_TREE = (
    ("Overview", ("Goal", "Consumers")),
    ("Scope", ("In Scope", "Out of Scope")),
    ("Behavior Contract", ("Inputs and Outputs", "Failure Behavior")),
    ("Acceptance Criteria", ("Criteria", "Verification Strategy")),
)
SPEC_FORM_EXTENSIONS = [
    {
        "id": "spec-lifecycle-traceability",
        "kind": "local_h3",
        "condition": (
            "a Spec in a status the body contract enforces (draft, in-review, "
            "approved, in-progress, blocked) maps each requirement member to its "
            "Spec criterion, its architecture or an explicit exclusion, and its "
            "verification method"
        ),
        "owner": "platform",
        "verification": "the body-contract check",
        "review": "when the Spec form version changes",
        "removal": "when Spec traceability has another registered owner",
        "authority_ref": "WS-ADR-0013",
        "parent_id": "spec.acceptance",
        "title": "Lifecycle Traceability",
    },
]
PLAN_FORM_EXTENSIONS: list[dict] = []
CORE_CHECK_COLUMNS = (
    "Check ID",
    "Guarantee",
    "Input",
    "Trust Boundary",
    "Required When",
    "Evidence",
)
CORE_WORK_UNIT_COLUMNS = (
    "Work Unit",
    "Outcome",
    "Depends On",
    "Owner",
    "Write Scope",
    "Acceptance",
    "Checks",
)
SPEC_FORM_TABLE_KEYS = {
    "Checks": ("spec.acceptance", CORE_CHECK_COLUMNS, 0, "Check ID"),
    "Criteria": (
        "spec.acceptance.1",
        ("Criterion ID", "Expected Result"),
        1,
        "Criterion ID",
    ),
    "Lifecycle Traceability": (
        "spec-lifecycle-traceability",
        ("Requirement ID", "Spec criterion", "Architecture", "Verification method"),
        1,
        "Spec criterion",
    ),
}
PLAN_FORM = ("sdlc/plan", "common/template-sdlc-plan")
PLAN_FORM_TREE = (
    ("Overview", ("Outcome", "Constraints")),
    ("Dependencies", ("Prerequisites", "Shared Resources")),
    ("Work Breakdown", ("Work Units", "Dependency Edges")),
    ("Verification Plan", ("Selected Checks", "Evidence Plan")),
    ("Promotion Map", ("Durable Owners", "Consumer Updates")),
)
PLAN_FORM_TABLE_KEYS = {
    "Units": ("plan.work", CORE_WORK_UNIT_COLUMNS, 0, "Work Unit"),
    "Checks": ("plan.verification", CORE_CHECK_COLUMNS, 0, "Check ID"),
    "Work Breakdown": (
        "plan.work.1",
        ("Work Unit", "Criteria", "Work", "Dependencies", "Task", "Verification"),
        1,
        "Work Unit",
    ),
    "Promotion": (
        "plan.promotion.1",
        ("Promotion ID", "Target Owner", "Acceptance", "Evidence"),
        1,
        "Promotion ID",
    ),
}
# An adopted form takes the target section IDs, <role>.<group> for
# an H2 and <role>.<group>.<n> for an H3; every other form keeps the slug IDs.
TARGET_GROUPS = {
    "guide": ("purpose", "prerequisites", "steps", "troubleshoot"),
    "runbook": ("trigger", "preflight", "procedure", "verification", "escalation"),
    "policy": ("purpose", "rules", "enforcement", "ownership"),
    "incident": ("impact", "response", "resolution"),
    "postmortem": ("facts", "causes", "actions"),
    "requirement": ("intent", "scope", "requirements", "relations"),
    "architecture": ("context", "structure", "behavior", "quality", "decisions"),
    "spec": ("intent", "scope", "behavior", "acceptance"),
    "plan": ("intent", "dependencies", "work", "verification", "promotion"),
    "root-readme": ("purpose", "start", "map", "support"),
    "stage-readme": ("scope", "contents", "use"),
    "service-readme": ("service", "use", "checks"),
    "skill": ("trigger", "procedure", "output", "verification"),
    # The Task form takes the core section IDs.
    "task": ("scope", "work", "evidence", "acceptance", "handoff"),
    "adr": ("context", "options", "decision", "consequences"),
    "agents": ("scope", "workflow", "limits", "verification"),
    "research": ("question", "sources", "analysis", "application"),
    "audit": ("scope", "findings", "actions"),
    "data-reference": ("purpose", "provenance", "interpretation"),
}
# A form whose ID differs from its core role takes the role's prefix.
CORE_PREFIX = {"adr": "decision", "agents": "agent-instructions"}


def section_id_of(
    form_id: str,
    position: int,
    title: str,
    n: int | None = None,
    child: str | None = None,
) -> str:
    groups = TARGET_GROUPS.get(form_id)
    if groups is not None:
        h2 = f"{CORE_PREFIX.get(form_id, form_id)}.{groups[position - 1]}"
        return h2 if n is None else f"{h2}.{n}"
    h2 = f"{form_id}-{slug(title)}"
    return h2 if child is None else f"{h2}-{slug(child)}"


SDLC_TASK_FORM = ("sdlc/task", "common/template-sdlc-task")
SDLC_TASK_FORM_TREE = (
    ("Scope", ("Objective and Parent", "Inputs and Authority")),
    ("Execution Log", ("Work Performed", "Blockers and Decisions")),
    ("Verification Evidence", ("Results", "Resolution Links")),
    ("Acceptance Decision", ("Criterion Decisions", "Remaining Conditions")),
    ("Handoff", ("Promotion Receipt", "Next Owner")),
)
SDLC_TASK_FORM_EXTENSIONS = [
    {
        "id": "task-lifecycle-traceability",
        "kind": "local_h3",
        "condition": (
            "a Task in a status the body contract enforces (draft, ready, "
            "in-progress, blocked) keeps, for each work item, its upstream Spec "
            "criterion, its result and its evidence, keyed by the Item of the core "
            "task.work_items row"
        ),
        "owner": "platform",
        "verification": "the body-contract check",
        "review": "when the Task form version changes",
        "removal": "when Task work items have another registered owner",
        "authority_ref": "WS-ADR-0013",
        "parent_id": "task.work",
        "title": "Lifecycle Traceability",
    },
    {
        "id": "task-residue-handoff",
        "kind": "local_h3",
        "condition": (
            "a Task that records residue (an open handoff, conflict, adoption or "
            "survey item) keeps it in one table of this name, after the evidence "
            "table, with a matching entry in the work residue ledger"
        ),
        "owner": "platform",
        "verification": "the work residue ledger check of scripts/validate-work-residue-ledger.py",
        "review": "when the work residue ledger design changes or the Task form version changes",
        "removal": "when the work residue ledger has another registered host for residue",
        "authority_ref": "WS-ADR-0013",
        "parent_id": "task.evidence",
        "title": "Residue Handoff",
    },
]
# The three core tables and the local Lifecycle Traceability table.
SDLC_TASK_FORM_TABLE_KEYS = {
    "Work Items": (
        "task.work",
        ("Item", "Work Unit", "Owner", "Status", "Blocker"),
        0,
        "Item",
    ),
    "Lifecycle Traceability": (
        "task-lifecycle-traceability",
        ("Item", "Upstream criterion", "Result", "Evidence"),
        1,
        "Item",
    ),
    "Results": (
        "task.evidence",
        (
            "Evidence ID",
            "Criteria",
            "Work Unit",
            "Method",
            "Input",
            "Tool and Config",
            "Command",
            "Exit",
            "Result",
            "Location",
            "Required",
            "Resolves",
        ),
        1,
        "Evidence ID",
    ),
    "Criterion Decisions": (
        "task.acceptance",
        (
            "Criterion",
            "Intent",
            "Acceptance",
            "Evidence",
            "Decision",
            "Accepted By",
            "Current Owner",
            "Reassigned To",
        ),
        1,
        "Criterion",
    ),
}
# The twenty-seven roles that carry a form; every other profile keeps its H2 lists.
FORM_PROFILES = (
    REQUIREMENT
    + SPEC_FORM
    + PLAN_FORM
    + SDLC_TASK_FORM
    + GUIDE
    + RUNBOOK
    + INCIDENT
    + POSTMORTEM
    + ROOT_FORM
    + STAGE_FORM
    + SERVICE_FORM
    + POLICY_GOVERNANCE
    + POLICY_OPERATIONS
    + AGENTS
    + SKILL_GOVERNANCE
    + SKILL_NATIVE
    + PACK_FORM
    + KNOWLEDGE_FORM
    + VOCABULARY_FORM
    + PROMPT_FORM
    + TASK_FORM
    + SCORE_FORM
    + RESULTS_FORM
    + GOVERNANCE_DOCUMENT_FORM
    + GOVERNANCE_ROLE_FORM
    + RESEARCH
    + AUDIT
    + DATA_REFERENCE
)
FORM_TEMPLATES = (
    REQUIREMENT[1],
    SPEC_FORM[1],
    PLAN_FORM[1],
    SDLC_TASK_FORM[1],
    GUIDE[1],
    RUNBOOK[1],
    INCIDENT[1],
    POSTMORTEM[1],
    ROOT_FORM[1],
    STAGE_FORM[1],
    STAGE_FORM[3],
    SERVICE_FORM[1],
    SERVICE_FORM[3],
    POLICY_GOVERNANCE[1],
    POLICY_OPERATIONS[1],
    AGENTS[1],
    SKILL_GOVERNANCE[1],
    SKILL_NATIVE[1],
    PACK_FORM[1],
    PACK_FORM[3],
    PACK_FORM[5],
    KNOWLEDGE_FORM[1],
    VOCABULARY_FORM[1],
    PROMPT_FORM[1],
    TASK_FORM[1],
    SCORE_FORM[1],
    RESULTS_FORM[1],
    GOVERNANCE_DOCUMENT_FORM[1],
    GOVERNANCE_ROLE_FORM[1],
    RESEARCH[1],
    AUDIT[1],
    DATA_REFERENCE[1],
)
LIFECYCLE_CONDITION = (
    "a document in a status the body contract enforces states its follow-up "
    "Task or an N/A reason"
)
INCIDENT_EXTENSIONS = [
    {
        "id": "incident-lifecycle-traceability",
        "kind": "local_h3",
        "condition": LIFECYCLE_CONDITION,
        "owner": "platform",
        "verification": "the body-contract check",
        "review": "when the Incident form version changes",
        "removal": "when incident lineage has another registered owner",
        "authority_ref": "WS-ADR-0013",
        "parent_id": "incident.resolution",
        "title": "Lifecycle Traceability",
    }
]
POSTMORTEM_EXTENSIONS = [
    {
        "id": "postmortem-lifecycle-traceability",
        "kind": "local_h3",
        "condition": LIFECYCLE_CONDITION,
        "owner": "platform",
        "verification": "the body-contract check",
        "review": "when the Postmortem form version changes",
        "removal": "when postmortem lineage has another registered owner",
        "authority_ref": "WS-ADR-0013",
        "parent_id": "postmortem.actions",
        "title": "Lifecycle Traceability",
    },
    {
        "id": "postmortem-what-went-well",
        "kind": "local_h3",
        "condition": (
            "a postmortem records controls or response actions that reduced impact"
        ),
        "owner": "platform",
        "verification": "the form tree check",
        "review": "when the Postmortem form version changes",
        "removal": "when the common Postmortem form gains a What Went Well H3",
        "authority_ref": "WS-ADR-0013",
        "parent_id": "postmortem.facts",
        "title": "What Went Well",
    },
]
INCIDENT_TABLE_KEYS = {
    "Events": (
        "incident.response.1",
        ("Timestamp", "Event", "Actor"),
        0,
        "Timestamp",
    ),
    "Actions": ("incident.response", CORE_ACTION_COLUMNS, 0, "Action"),
    "Lifecycle Traceability": (
        "incident-lifecycle-traceability",
        ("Timeline or action", "Evidence", "Follow-up Task"),
        1,
        "Timeline or action",
    ),
}
POSTMORTEM_TABLE_KEYS = {
    "Actions": ("postmortem.actions", CORE_ACTION_COLUMNS, 0, "Action"),
    "Lifecycle Traceability": (
        "postmortem-lifecycle-traceability",
        (
            "Root cause or action",
            "Owner and due state",
            "Follow-up Task",
            "Feedback target",
        ),
        1,
        "Root cause or action",
    ),
}
GUIDE_EXTENSION = {
    "id": "guide-lifecycle-traceability",
    "kind": "local_h3",
    "condition": (
        "a guide in a status the body contract enforces (draft, in-review, "
        "active, deprecated) states its promoted owner or an N/A reason"
    ),
    "owner": "platform",
    "verification": "the body-contract check",
    "review": "when the Guide form version changes",
    "removal": "when guide lineage has another registered owner",
    "authority_ref": "WS-ADR-0013",
    "parent_id": "guide.troubleshoot",
    "title": "Lifecycle Traceability",
}
GUIDE_TABLE_KEYS = {
    "Steps": ("guide.steps", CORE_STEP_COLUMNS, 0, "Step"),
    "Lifecycle Traceability": (
        "guide-lifecycle-traceability",
        ("Promoted owner", "Audience outcome", "Operating surface"),
        1,
        "Promoted owner",
    ),
}


def load_raw() -> dict:
    return json.loads((ROOT / "docs/99.templates/registry.json").read_text("utf-8"))


def section(
    section_id: str,
    title: str,
    level: int,
    parent: str | None,
    order: int,
    *,
    requiredness: str = "required",
    condition: str = "always",
    link_only: bool | None = None,
    children: tuple[dict, ...] = (),
) -> dict:
    item = {
        "section_id": section_id,
        "level": level,
        "parent_id": parent,
        "title": title,
        "order": order,
        "requiredness": requiredness,
        "condition": condition,
        "content": f"{title} content",
        "required_content": [f"State the {title}."],
        "prohibited_content": [f"Never leave {title} empty."],
        "empty_policy": (
            "omit_when_condition_false"
            if requiredness == "conditional"
            else "explain_none_or_not_applicable"
        ),
        "validation_ids": ["FORM-STRUCTURE"],
        "children": list(children),
    }
    if link_only is not None:
        item["link_only"] = link_only
    return item


def guide_sections() -> list[dict]:
    return [
        section(
            "g-overview",
            "Overview",
            2,
            None,
            1,
            children=(
                section("g-purpose", "Purpose", 3, "g-overview", 1),
                section("g-context", "Context", 3, "g-overview", 2),
            ),
        ),
        section(
            "g-procedure",
            "Procedure",
            2,
            None,
            2,
            children=(
                section("g-steps", "Steps", 3, "g-procedure", 1),
                section(
                    "g-rollback",
                    "Rollback",
                    3,
                    "g-procedure",
                    2,
                    requiredness="conditional",
                    condition="the procedure changes state",
                ),
            ),
        ),
        section("g-related", "Related Documents", 2, None, 3, link_only=True),
    ]


def extension(**fields: object) -> dict:
    item = {
        "id": "g-ext",
        "kind": "local_h3",
        "condition": "the guide covers a cluster-specific step",
        "owner": "platform",
        "verification": "tests/test_common_form_tree.py",
        "review": "each release",
        "removal": "when no guide needs it",
        "authority_ref": "WS-ADR-0013",
        "parent_id": "g-procedure",
        "title": "Cluster Notes",
    }
    item.update(fields)
    return item


def definition(**fields: object) -> dict:
    item = {
        "contract_id": "COMMON-DOC-FORM-1",
        "contract_version": "2.0.0",
        "purpose": "Give authors the guide form.",
        "responsibility": "One guide per procedure.",
        "non_goals": ["Runbook steps"],
        "policy_refs": ["docs/00.workspace/03.process/0002-document-authoring.md"],
        "vocabulary_refs": ["docs/99.templates/registry.json"],
        "applicability": "Stage 05 guides",
        "consumer_paths": ["scripts/validate-markdown-profiles.py"],
        "validation": {
            "positive": ["tests/test_common_form_tree.py"],
            "negative": ["tests/test_common_form_tree.py"],
            "regression": ["tests/test_common_form_tree.py"],
        },
        "migration": {
            "meaning_map": "H2 headings map to form sections",
            "retained_history": "completed documents keep their headings",
            "rollback": "revert the change",
        },
        "tables": [],
    }
    item.update(fields)
    return item


def form(role: str, sections: list[dict], extensions: list[dict] | None = None) -> dict:
    return {
        "form_id": role,
        "title": f"{role} form",
        "h1": "{{document_title}}",
        "language_rule": "English body",
        "extension_policy": "Register every local heading.",
        "sections": sections,
        "extensions": extensions or [],
    }


def with_form(
    raw: dict,
    role: str,
    profile_ids: tuple[str, ...],
    sections: list[dict],
    *,
    extensions: list[dict] | None = None,
    definitions: bool = True,
) -> dict:
    """A temporary registry that gives one role a form and moves its profiles to it."""

    candidate = copy.deepcopy(raw)
    for profile in candidate["profiles"]:
        if profile["id"] in profile_ids:
            profile["document_role"] = role
            profile["relationships"]["body_contract"] = None
            if profile["mode"] == "template":
                profile.pop("template_definition", None)
                if definitions:
                    profile["template_definition"] = definition()
    forms = candidate["common_forms"]["forms"]
    replacement = form(role, sections, extensions)
    # Keep the registry order: swap the role's form in place, else append it.
    if any(item["form_id"] == role for item in forms):
        candidate["common_forms"]["forms"] = [
            replacement if item["form_id"] == role else item for item in forms
        ]
    else:
        forms.append(replacement)
    return candidate


def rules_of(raw: dict) -> set[str]:
    try:
        CONTRACTS.validate_registry(ROOT, raw)
    except CONTRACTS.DocumentContractError as error:
        return {item.rule_id for item in error.diagnostics}
    return set()


def lists_of(**lists: list[str]) -> dict:
    """A `sections` value as a registry of an earlier MAJOR carried it."""

    return {"required": [], "optional": [], "forbidden": [], **lists}


def semantic_rules_of(raw: dict) -> set[str]:
    """The rules of the semantic registry check, which runs past the schema: the
    schema refuses a `sections` key first, so its own rule is read directly."""

    return {
        item.rule_id for item in CONTRACTS._terminal_semantic_diagnostics(ROOT, raw)
    }


def profile_of(raw: dict, profile_id: str) -> dict:
    return next(item for item in raw["profiles"] if item["id"] == profile_id)


def guide_tables(raw: dict) -> list[dict]:
    return profile_of(raw, GUIDE[1])["template_definition"]["tables"]


H1 = "# Guide title"
OVERVIEW = (
    "## Overview",
    "### Purpose",
    "Explain why the guide exists.",
    "### Context",
    "Name where the guide applies.",
)
PROCEDURE = ("## Procedure", "### Steps", "Run the command and read the output.")
RELATED = ("## Related Documents", "- [Specification](spec.md)")
GUIDE_PATH = PurePosixPath("docs/05.operations/01.guides/0001-temporary-guide.md")


def md(*blocks: str) -> str:
    return "\n\n".join(blocks) + "\n"


VALID = md(H1, *OVERVIEW, *PROCEDURE, *RELATED)


def typed_profiles(raw: dict) -> dict:
    registry = CONTRACTS.validate_registry(ROOT, raw)
    return {profile.profile_id: profile for profile in registry.profiles}


STEPS = (
    "| Step | Action | Expected Result | On Failure |\n"
    "| --- | --- | --- | --- |\n| 1 | Run | Read | Stop |"
)
OTHER = "| Name | Value |\n| --- | --- |\n| a | b |"
LIFECYCLE = (
    "| Promoted owner | Audience outcome | Operating surface |\n"
    "| --- | --- | --- |\n| N/A | Readers | Surface |"
)


def guide_body(actions: str, verification: str = "") -> str:
    return md(
        "# Guide",
        "## Procedure",
        "### Steps",
        actions,
        "### Expected Results",
        "Pass.",
        "## Troubleshooting",
        "### Next Action",
        "None.",
        *((verification,) if verification else ()),
    )


RUNBOOK_PATH = PurePosixPath("docs/05.operations/03.runbooks/0001-temporary-runbook.md")
RUNBOOK_STEPS = (
    "| Step | Action | Expected Result | On Failure |\n"
    "| --- | --- | --- | --- |\n| 1 | Restart | Ready | Stop and call the owner |"
)
RUNBOOK_BODY = md(
    "# Runbook title",
    "## Trigger and Scope",
    "### Trigger\n\nAn alert starts it.",
    "### Targets\n\nOne service.",
    "## Preflight",
    "### Authority\n\nOwner approval.",
    "### Environment\n\nBackup exists.",
    "## Procedure",
    "### Steps\n\nRun it.",
    "### Stop Conditions\n\nStop on error.",
    "## Verification",
    "### Expected Results\n\nRead the status.",
    "### Unverified Conditions\n\nNone recorded.",
    "## Escalation",
    "### Next Owner\n\nCall the owner.",
    "### Recovery or Forward Repair\n\nUndo step 1.",
)


RECORD_SCHEMA = ROOT / "docs/99.templates/01.contracts/template-definition.schema.json"

# The research, audit and data-reference core-role forms outside the
# first sixteen also take the common contract.
COMMON_RECORD_ROLES = frozenset(FORM_IDS[:16]) | {"research", "audit", "data-reference"}

HEADINGS_EXTENSION = {
    "id": "provider-native-empty-headings",
    "condition": "the files are read by a native runtime whose own format fixes their shape",
    "owner": "platform",
    "verification": "REGISTRY_TEMPLATE_EXTENSION",
    "review": "when a provider's native file format changes",
    "removal": "when provider-native receives a form in common_forms",
}


def current_rules(raw: dict) -> set[str]:
    return {item.rule_id for item in CONTRACTS.current_registry_diagnostics(ROOT, raw)}


def record_schema() -> dict:
    return json.loads(RECORD_SCHEMA.read_text("utf-8"))


def record_errors(record: dict) -> list:
    return schema_errors(record_schema(), record)


def form_headings(item: dict) -> dict:
    """The form section as a package heading: every field but the local flag and
    the section core members, which stay in the registry."""

    return {
        **{
            key: value
            for key, value in item.items()
            if key not in {"link_only", "children", "core"}
        },
        "children": [form_headings(child) for child in item["children"]],
    }


def core_bound_guide(raw: dict) -> dict:
    """Bind the guide form to a small synthetic core whose one table
    the guide template carries exactly; the real core members arrive per unit."""

    form = next(f for f in raw["common_forms"]["forms"] if f["form_id"] == "guide")
    columns = [
        {
            "key": "step",
            "label": "Step",
            "value_type": "integer",
            "meaning": "order",
            "required": True,
        },
        {
            "key": "action",
            "label": "Action",
            "value_type": "enum",
            "meaning": "allowed action",
            "required": True,
            "allowed_values": ["run", "check"],
        },
    ]
    form["core_role"] = "guide"
    form["core"] = {
        "purpose": "p",
        "non_goals": "n",
        "metadata_policy": {},
        "tables": [
            {
                "table_id": "guide.steps",
                "section_id": "guide.steps",
                "required_when": "ordered_procedure",
                "columns": columns,
                "empty_policy": "no invented rows",
            }
        ],
        "language": {},
        "status": "s",
        "relationships": {},
        "lifecycle": {},
        "rules": ["r"],
    }
    stack = list(form["sections"])
    while stack:
        item = stack.pop()
        stack.extend(item["children"])
        item["core"] = {
            "title_ko": "t",
            "required_when": item["condition"],
            "content_rule": "c",
        }
        if item["level"] == 2:
            item["core"].update(prohibited_content="x", empty_policy="e")
    table = next(t for t in guide_tables(raw) if t["name"] == "Steps")
    table.update(
        table_id="guide.steps",
        section="guide.steps",
        required_when="ordered_procedure",
        empty_policy="no invented rows",
        columns=[
            {
                "key": c["label"],
                "id": c["key"],
                "data_type": c["value_type"],
                "meaning": c["meaning"],
                "required": c["required"],
                **(
                    {"allowed_values": c["allowed_values"]}
                    if "allowed_values" in c
                    else {}
                ),
            }
            for c in columns
        ],
    )
    return raw


def unbind_guide(raw: dict) -> dict:
    """The guide form without its core binding, so that a test of a
    local table rule can use the guide tables as a plain local fixture."""

    form = next(f for f in raw["common_forms"]["forms"] if f["form_id"] == "guide")
    del form["core_role"], form["core"]
    stack = list(form["sections"])
    while stack:
        item = stack.pop()
        stack.extend(item["children"])
        del item["core"]
    for table in guide_tables(raw):
        for key in ("table_id", "required_when", "empty_policy"):
            table.pop(key, None)
        table.setdefault("authority_ref", "WS-ADR-0013")
        for column in table["columns"]:
            column.pop("id", None)
    return raw


__all__ = [
    "A02B_FORMS",
    "A02B_TEMPLATES",
    "AGENTS",
    "AGENTS_TABLE_KEYS",
    "AGENTS_TREE",
    "ARCHITECTURE_INTERFACE_COLUMNS",
    "AUDIT",
    "AUDIT_EXTENSIONS",
    "AUDIT_FINDINGS",
    "AUDIT_TABLE_KEYS",
    "AUDIT_TREE",
    "AUTHORITY",
    "COMMON_RECORD_ROLES",
    "CONTRACTS",
    "CORE_ACTION_COLUMNS",
    "CORE_CHECK_COLUMNS",
    "CORE_PREFIX",
    "CORE_STEP_COLUMNS",
    "CORE_WORK_UNIT_COLUMNS",
    "DATA_REFERENCE",
    "DATA_REFERENCE_SCHEMA",
    "DATA_REFERENCE_TABLE_KEYS",
    "DATA_REFERENCE_TREE",
    "FORMER_REFERENCE_H2",
    "FORM_IDS",
    "FORM_PROFILES",
    "FORM_TEMPLATES",
    "GOVERNANCE_DOCUMENT_FORM",
    "GOVERNANCE_DOCUMENT_TREE",
    "GOVERNANCE_FORMS",
    "GOVERNANCE_ROLE_FORM",
    "GOVERNANCE_ROLE_H3",
    "GOVERNANCE_ROLE_TREE",
    "GUIDE",
    "GUIDE_EXTENSION",
    "GUIDE_PATH",
    "GUIDE_TABLE_KEYS",
    "GUIDE_TREE",
    "H1",
    "HEADINGS_EXTENSION",
    "INCIDENT",
    "INCIDENT_EXTENSIONS",
    "INCIDENT_TABLE_KEYS",
    "INCIDENT_TREE",
    "KNOWLEDGE_FORM",
    "KNOWLEDGE_FORM_TREE",
    "LIFECYCLE",
    "LIFECYCLE_CONDITION",
    "LINKS",
    "LOCAL_FORMS",
    "LOCAL_LINK_ONLY",
    "LOCAL_PROFILE_TABLES",
    "LOCAL_SOURCES",
    "LOCAL_TABLES",
    "LOCAL_TEMPLATES",
    "MARKDOWN",
    "OTHER",
    "OVERVIEW",
    "PACK_CLOSURES",
    "PACK_EXTENSIONS",
    "PACK_FORM",
    "PACK_FORM_TREE",
    "PACK_NOT_REQUIRED",
    "PLAN_FORM",
    "PLAN_FORM_EXTENSIONS",
    "PLAN_FORM_TABLE_KEYS",
    "PLAN_FORM_TREE",
    "POLICY_EXTENSION",
    "POLICY_GOVERNANCE",
    "POLICY_GOVERNANCE_TABLE_KEYS",
    "POLICY_LEVELS_TABLE",
    "POLICY_OPERATIONS",
    "POLICY_OPERATIONS_TABLE_KEYS",
    "POLICY_RULES_COLUMNS",
    "POLICY_RULES_OPTIONAL",
    "POLICY_RULES_TABLE",
    "POLICY_TREE",
    "POSTMORTEM",
    "POSTMORTEM_EXTENSIONS",
    "POSTMORTEM_TABLE_KEYS",
    "POSTMORTEM_TREE",
    "PROCEDURE",
    "PROMPT_FORM",
    "PROMPT_FORM_TREE",
    "Path",
    "PurePosixPath",
    "RECORD_SCHEMA",
    "REGISTRY_CHECK",
    "RELATED",
    "REQUIREMENT",
    "REQUIREMENT_COLUMNS",
    "REQUIREMENT_EXTENSIONS",
    "REQUIREMENT_QUALITY_COLUMNS",
    "REQUIREMENT_TABLE_KEYS",
    "REQUIREMENT_TREE",
    "RESEARCH",
    "RESEARCH_EXTENSIONS",
    "RESEARCH_SOURCES",
    "RESEARCH_TABLE_KEYS",
    "RESEARCH_TREE",
    "RESULTS_FORM",
    "RESULTS_FORM_TREE",
    "RESULTS_TABLES",
    "ROLE_BINDINGS",
    "ROOT",
    "ROOT_FORM",
    "ROOT_FORM_TREE",
    "ROOT_TABLE_KEYS",
    "RUNBOOK",
    "RUNBOOK_BODY",
    "RUNBOOK_EXTENSIONS",
    "RUNBOOK_PATH",
    "RUNBOOK_STEPS",
    "RUNBOOK_TABLE_KEYS",
    "RUNBOOK_TREE",
    "SCORE_FORM",
    "SCORE_FORM_TREE",
    "SCORE_TABLES",
    "SDLC_TASK_FORM",
    "SDLC_TASK_FORM_EXTENSIONS",
    "SDLC_TASK_FORM_TABLE_KEYS",
    "SDLC_TASK_FORM_TREE",
    "SERVICE_FORM",
    "SERVICE_FORM_TREE",
    "SERVICE_TABLE_KEYS",
    "SKILL_EXTENSION",
    "SKILL_GOVERNANCE",
    "SKILL_NATIVE",
    "SKILL_TABLE_KEYS",
    "SKILL_TREE",
    "SMALL_FORMS",
    "SPEC_FORM",
    "SPEC_FORM_EXTENSIONS",
    "SPEC_FORM_TABLE_KEYS",
    "SPEC_FORM_TREE",
    "STAGE_FORM",
    "STAGE_FORM_TREE",
    "STAGE_TABLE_KEYS",
    "STEPS",
    "TARGET_GROUPS",
    "TASK_FORM",
    "TASK_FORM_TREE",
    "TASK_TABLES",
    "VALID",
    "VOCABULARY_FORM",
    "VOCABULARY_FORM_TREE",
    "VOCABULARY_TABLES",
    "_load_script",
    "annotations",
    "copy",
    "core_bound_guide",
    "current_rules",
    "definition",
    "extension",
    "form",
    "form_headings",
    "guide_body",
    "guide_sections",
    "guide_tables",
    "has_common_envelope",
    "importlib",
    "json",
    "lists_of",
    "load_raw",
    "md",
    "payload_markdown",
    "profile_of",
    "re",
    "record_errors",
    "record_schema",
    "rules_of",
    "schema_errors",
    "section",
    "section_id_of",
    "semantic_rules_of",
    "slug",
    "sys",
    "typed_profiles",
    "unbind_guide",
    "with_form",
]
