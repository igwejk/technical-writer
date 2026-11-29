# Technical Writer

An expert technical writer for GitHub Copilot. The **Technical Writer** agent works out which document the reader needs, then hands the writing to a specialist authoring skill for that document type. There are 38 types, from white papers and RFCs to runbooks, API references and root cause analyses.

## How it works

1. The agent (`com.github.copilot/agents/technical-writer.agent.md`) identifies the operation: create, revise, review, transform, or advise on type.
2. The `technical-document-routing` skill chooses the type from the reader's question rather than the requested title, using the [taxonomy](skills/technical-document-routing/references/technical-writing-types.md).
3. The matching `<type>-authoring` skill establishes the brief, writes and revises, reviews the draft as each reader, and returns only the document.

Every authoring skill follows the [authoring skill standard](docs/authoring-skill-standard.md), modelled on [whitepaper authoring](skills/whitepaper-authoring/SKILL.md). Each skill also works on its own, without the agent.

## Install

Install the whole plugin (agent and skills):

```sh
copilot plugin install igwejk/technical-writer
```

Then select the **Technical Writer** agent, or ask for a document and let a skill activate by its description.

## Skills

The [routing skill](skills/technical-document-routing/SKILL.md) lists every document type and its authoring skill. They are grouped as follows:

- **Position and decision:** white paper, case study, scoping document, RFC, ADR.
- **Requirements and design:** requirements specification, architecture guide, reference architecture, technical design document, threat model.
- **Technical guides:** implementation, migration, security hardening, best practices, governance.
- **Policy and compliance:** policy, standard, control-mapping matrix.
- **Learning:** README, quick start, tutorial, how-to guide, conceptual guide, FAQ.
- **Reference and change:** configuration and command reference, API reference, changelog, release notes.
- **Delivery and operations:** playbook, runbook, SOP, troubleshooting guide, handover manual.
- **Verification and evidence:** test or validation plan, assessment report, proof-of-concept report, incident report, RCA.

## Contributing

To add or change a skill, follow the [standard](docs/authoring-skill-standard.md) and update the routing table. Then run the validator, which also runs in CI:

```sh
python3 scripts/validate.py
```
