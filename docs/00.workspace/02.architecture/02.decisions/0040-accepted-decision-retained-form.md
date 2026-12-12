---
title: "Accepted Decision Retained Form"
version: "1.0.4"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-02"
artifact_id: "ADR-0040"
---

# ADR-0040: Accepted Decision Retained Form

## Context

### Problem and Drivers

[ADR-0037](./0037-registry-common-form-model.md) Decision 5 says the H2 lists
stay only for profiles whose role has no form yet, and that the change that
moves the last role removes the lists and their checks. Decision 2 of the same
record says a role receives its form only in the change that moves its
documents, and its Follow-up says the ADR family keeps its current form for
accepted ADRs until each is replaced. The two cannot both hold once
the ADR role receives its form: the accepted ADRs keep seven H2 that the form
tree does not have, so their lists and the checks that read them must outlive
the change that moves the last role. [ADR-0039](./0039-registry-schema-version-semver.md)
is the last accepted ADR written in the form of its day.

On 2026-11-14 the user decided that the accepted-ADR exception is a retained
form bounded by a closed identity range, and that the range runs from the earliest ADR to
ADR-0039. The sixty-one identities include numbers whose ADR has
left the tree, which `LIFECYCLE-IDENTITY-REUSE` already refuses to mint again.
[REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md)
makes the registry the single machine owner of document form;
[AD-0004](../01.descriptions/0004-workspace-agent-governance-platform.md) is the
governance view.

### Decision Scope

This record covers the ADR role only: the form an accepted ADR is checked
against, the key `layer`, and how the removal in ADR-0037 Decision 5 reads for
the ADR role. It changes no accepted ADR, no other role's form and no lifecycle
state. The removal of the H2-list model for profiles, of `_form_headings` and of
the list-mode checks stays with the change that moves the last role.

## Options

### Considered Options

- **Retain through ADR-0038:** rejected; ADR-0039 was accepted before this change lands and is written in the old form.
- **Retain by status alone:** rejected; an ADR accepted in the common form would
  fail against the retained lists.
- **Migrate every accepted ADR to the common form:** rejected; an
  accepted ADR is kept in the form it was accepted in, and an accepted decision is never
  edited in place.
- **Remove the lists with the last role regardless:** rejected; the accepted
  ADRs would then have no H2 contract at all.

### Trade-offs

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

| Alternative | Trade-off |
| --- | --- |
| Closed identity range (chosen) | Two heading models coexist for the ADR role until each ADR in the range is replaced; the bound and its check keep the range from widening unnoticed. |
| Retain through ADR-0038 | Needs one more accepted ADR to be migrated or exempted, which breaks the rule that an accepted ADR keeps its accepted form. |
| Retain by status alone | Makes the exception open-ended, so a new accepted ADR could keep the old form. |
| Migrate every accepted ADR | Rewrites accepted decisions and their approval history. |
| Remove the lists with the last role regardless | Leaves 36 accepted ADRs unchecked. |

## Decision

### Chosen Option

1. **Retained form.** An accepted ADR whose identity is in the range from the earliest ADR to ADR-0039
   keeps the seven H2 it was accepted with (Overview, Context, Decision,
   Explicit Non-goals, Consequences, Alternatives, Traceability). The registry
   holds them as one `retained_form` extension of the ADR form, bounded by an
   anchored identity expression that matches those sixty-one identities and
   nothing else.
2. **Common form after the range.** Every ADR written after ADR-0039 takes the
   common ADR form in every status, `accepted` included. The bound is closed:
   the registry check refuses a bound of the ADR role that matches ADR-0040,
   and the bound is never widened.
3. **Narrowing of ADR-0037 Decision 5.** The H2 lists and list checks of
   profiles leave with the change that moves the last role, as Decision 5 says.
   The retained H2 lists of the accepted ADRs in the range are not profile
   lists. They stay, with their checks, as a registered extension under
   Decision 2 until a successor replaces each of those ADRs. This record
   replaces no paragraph of ADR-0037 and every other clause of it stays.
4. **Layer key.** The key `layer` stays only on an accepted ADR inside the same
   range and is never added to a new document, so both accepted-ADR exceptions
   share the one identity discriminator.

### Authority and Effect

The current user is the decision maker and accepted this decision on
2026-11-14. The acceptance is recorded in the owning Task. It accepts no criterion by itself. The narrowing applies from the time this record
was set `accepted`, and ADR-0037 carries one dated current-state
clarification that links this record.
Compliance is confirmed by the registry, Markdown profile, links and lifecycle
validators, the regression tests and the owning Task.

#### Sources

- **Requirements:** [REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0003-FR-0013](../../../01.requirements/0003-workspace-agent-governance-platform.md).
- **Architecture:** [AD-0004](../01.descriptions/0004-workspace-agent-governance-platform.md).

#### Supersession

This record supersedes no ADR. It narrows Decision 5 of
[ADR-0037](./0037-registry-common-form-model.md) as Decision 3 states and
leaves every other clause of it in force.

### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [ADR-0037](./0037-registry-common-form-model.md) | Narrows only Decision 5 by dated clarification; replaces no paragraph and every other clause stays | N/A — no current Spec package |

## Consequences

### Impacts

- **Positive:** the ADR role has a form and a TemplateDefinition, a new ADR
  starts from the common form, and the exception is a registered, bounded and
  checked extension instead of an open status rule.
- **Negative:** a reader must combine ADR-0037 with this record until each ADR
  in the range is replaced.
- **Operational:** the bound is an anchored expression over the artifact
  identity, and `layer` follows it.

### Follow-up

The retained form is removed when no ADR in the range remains in the tree, each
having been replaced by a successor. The change that removes the H2-list model
for profiles keeps this extension.
