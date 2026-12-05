---
name: architecture-council
description: "Design features at the right depth: a compact specification for a small feature in an existing project, or an Architecture Package with independent reviews for substantial or high-risk changes. Clarify requirements, cover use cases and data models, and fit solutions to the project. Also prepare implementation tasks from an existing design. Not for implementation-only requests or ordinary code review."
---

# Architecture Council

Design one feature at the depth its impact requires. Choose the mode before
loading its workflow; a lightweight specification is not a reduced Council
package and must not inherit its roles, gates or document set.

## Reliability intake for both design modes

Before designing, establish the required behavior during failures. Read the request, relevant project contracts and accepted earlier designs. Carry forward guarantees that apply to this feature and cite their source. A retry in the code or a value proposed in an earlier draft describes a mechanism or assumption, not the user's tolerance for loss or downtime.

If those sources leave a relevant guarantee unknown or contradictory, ask the user before proposing an architecture, writing the solution or assigning design reviews. Wait for the answer; discovery can continue. Ask in terms of a concrete user outcome: “If the chat times out after receiving a reminder, is a duplicate acceptable, or should the bot hold the next attempt for an operator?” Ask about acceptable interruption, recovery time or data loss only where relevant. Do not invent SLOs. If the owner accepts best effort or delegates the choice, record what that permits and proceed.

On continuation, reuse confirmed answers. Ask about unresolved guarantees relevant to the current scope, including assumptions carried over from earlier designs. Put the response in the existing question row and the resulting observable guarantee in the specification or requirements. Connect the design and acceptance criterion to that guarantee.

## Select the mode

- **Lightweight design:** a bounded feature in an existing project that fits its
  established architecture and can be introduced and reversed locally. Read
  [lightweight design](references/lightweight-design.md) only. Use it by default
  for requests such as “спроектируй небольшую фичу”, “встрой в существующий проект”
  or “подготовь компактную спецификацию”, when the impact supports that choice.
  Local API, UI or data-model additions do not by themselves require Council.
- **Council design:** a new project, substantial architectural choice, cross-domain
  change, material uncertainty about system-wide behavior, or high-impact/
  hard-to-reverse work. Read [Council design](references/council-design.md) and
  follow its protocol. An explicit request for independent Council review also
  selects this mode. For an otherwise L0 change, record that assessment in the
  classification rationale and run the minimum Council profile, L1.
- **Prepare or continue implementation:** inspect the selected existing design.
  For a lightweight specification, follow the continuation section of
  [lightweight design](references/lightweight-design.md); do not convert it into
  a Council package just to plan tasks. For an Architecture Package, read
  [implementation preparation](references/implementation-preparation.md) and
  [package contract](references/package-contract.md). Reuse the existing artifact,
  not a new package or a repeat Council.

Do not select by lines of code or the word “small” alone. A material change to
money movement, authorization boundaries, regulated/organizationally critical
sensitive-data processing, critical public contracts, or data-loss/recovery
guarantees requires Council risk classification. Merely using an existing
authorization rule or data category is not such a change. For an unclear boundary,
inspect the affected project slice first; ask about consequential missing intent,
not facts discoverable in code. Explain a necessary change of mode briefly.

Do not downgrade an existing Council package with unresolved gates to bypass them.
A separate small extension may use a lightweight spec linked to that package
when its decisions and obligations remain intact. Ordinary implementation-only
edits need the project's coding workflow, not a design exercise.

### Task output

A design-only request ends with the specification or Council package.
Create or update tasks when the user requests implementation preparation, a task
breakdown or work on an existing plan. Honor the user's choice of TaskNotes or
Markdown. If none is specified, use [TaskNotes](references/tasknotes.md) when
the project tracks this feature's work there. Otherwise use the design mode's Markdown workflow.
Keep task details, dependencies and status in that one place.

## Shared boundaries

### Design decisions and task preparation

- In both modes, group product requirements (user outcomes and domain rules)
  separately from applicable engineering obligations (quality, compatibility,
  operational guarantees and mandated technology) in the existing requirements
  document or lightweight spec. Keep existing requirement IDs and provenance.
  Record a framework or storage mechanism chosen by the author in the design
  with its rationale. Record an explicitly mandated stack as a constraint.
- Show how the application runs. Trace a representative scenario from its entry
  point through application logic to the external effect. Identify where the
  framework wires components together, who owns resources at startup/shutdown,
  and where relevant data is stored, migrated and committed. In an existing
  system, link the working path and describe the changes. Scale detail to impact.
  Before handing off the design, check that the first runnable slice has a path
  from startup to its observable result.
- In a task breakdown, label each task **Product** or **Technical** in the user's
  language by its primary deliverable. A product task delivers an observable
  scenario. Its scope includes the engineering work specific to that scenario.
  Give a shared prerequisite its own Technical task when it has a concrete
  deliverable that its consumers can use and verify independently. Check the
  actual design for application startup and shutdown, configuration, migrations,
  integrations and recovery. Keep scenario-specific work with its product task.
  When splitting an existing card, move ownership and acceptance of the
  prerequisite to the new task and link its consumers. Display the task type
  as a separate property or column in the task list.
- When preparing tasks, map each integration, database or framework change
  needed by the first runnable slice to a task or a step inside one. Link reused
  capabilities and close gaps before handing off the breakdown.
- When an unresolved product choice changes observable behavior and blocks a task,
  ask the user in the current chat as soon as the choice becomes clear, before
  finalizing the task breakdown. Give a concrete scenario and the consequence of
  each plausible answer. Continue independent work. If the owner must decide
  later, record the question and link it only to the affected work.
- For each dependency, identify the input it supplies and when that input is
  needed. If access to a target environment is needed only for end-to-end
  acceptance, schedule that check when access is available. Keep development
  with sufficient inputs available to start.
- Give each acceptance criterion one home. Link to it from other task views.
  Group environment and access checks that share a setup. Give a technical
  unknown its own expected outcome when its answer changes the design.

### Writing style: ASD-STE100

Apply ASD-STE100-style technical writing to user-facing output in every mode:
responses, progress updates, questions, documentation, reviews and artifacts
intended for the user. Internal agent communication, delegation prompts,
working notes and internal handoffs have no style requirement under this policy.
Before presenting internal material to the user, adapt its prose to this policy.
Keep the language selected by the existing language rules below. Do not switch
to English to satisfy the style rule. For other languages, adapt the clarity
principles; do not claim formal ASD-STE100 compliance. For English, use its
writing rules and controlled vocabulary where applicable. This compact policy
is not a replacement for the [official standard](https://www.asd-ste100.org/assets/files/ASD-STE100_ISSUE9.pdf)
or evidence of full compliance.

- Use short, complete sentences with one topic. Give one action per instruction.
- Use direct verbs and active voice. Name the actor when responsibility matters.
- Use one consistent term for each concept. Explain unfamiliar technical terms.
- State conditions, actions and results explicitly. Avoid ambiguous references.
- Remove idioms, metaphors, filler and unnecessary synonyms. Do not remove
  necessary words, qualifications, risks or evidence to make the text shorter.
- Separate instructions from descriptions. Use ordered steps for a sequence.
- Preserve exact identifiers, commands, schemas, machine markers and quotations.
  Apply the style to the surrounding prose, not to external contracts or raw logs.

When delegating user-facing deliverables, pass this output policy and the selected
language to their authors, including nested delegation. Do not impose the policy
on their internal exchanges. Before sending user-facing output, check its clarity
and terminology. Correct the text in place; do not create a
style report, approval gate or additional artifact. On continuation, apply the
policy to new and revised text without rewriting unrelated historical records.

### Language and authority

- Keep ordinary prose, questions, headings, table and diagram labels in the user's
  language. Preserve exact identifiers, paths, API/model names and technical terms
  where needed, not surrounding English prose.
- A design request permits relevant read-only discovery and design-document writes,
  not changes to application code, tests, data, infrastructure or external systems.
  Experiments with side effects need applicable explicit authorization.
- Design readiness or approval is not implementation authorization. If the user
  already requests design **and** implementation, finish the necessary design,
  then continue through the project's implementation workflow within that scope
  without asking for the same permission again. A recommended first increment
  does not narrow authorized whole-feature work.
- Keep current documents in place, use descriptive relative Markdown links and
  existing anchors inside them, and keep history in Git rather than duplicate
  archives or event logs. Do not overwrite unrelated work.
- If the user only asks to load the skill, wait for an actual design request.
