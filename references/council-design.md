# Полное проектирование через Council

Use the [protocol reading guide](protocol.md#как-пользоваться-протоколом). Start with classification and the applicable stage matrix (§3). Consult the role rules (§4) when assigning reviewers and the current stage (§§6–7) before executing it. Check the handoff criteria (§§14–16) before presenting the package.

Read [decisions.md](decisions.md) only when a rule is
ambiguous, challenged, or needs its original rationale. Do not load it by
default.

Use [../assets/template-manifest.yaml](../assets/template-manifest.yaml) to determine
which artifacts are required for the selected level, context, and roles.
Read [package-contract.md](package-contract.md) when
initializing, resuming, or validating a package; preserve its machine markers
while translating human-readable text. Treat
files under `assets/feature-package/` as output templates, not as instructions
to load into context all at once.

## Start the run

1. Apply the language and authority rules in [SKILL.md](../SKILL.md).
2. Establish the feature boundary, goal, project context, evidence location and package destination.
3. Apply the shared reliability intake before developing options or assigning design reviews.
4. Classify the change using protocol §3. Record the impact assessment and the reason for the selected Council profile. For an explicit independent review of an L0 change use the L1 execution profile.
5. Keep the mandatory core for the level/context and add specialist roles
   triggered by the feature's risks. The initializer adds the mandatory core.
6. Create the package with the deterministic initializer. Resolve this skill's
   installed directory first, then run:

   ```bash
   python3 <skill-dir>/scripts/init_feature_package.py --package-root architecture \
     --level L2 \
     --context brownfield \
     --language ru \
     --feature "Синхронизация календаря" \
     --roles domain_architect,implementation_maintainability
   ```

The bundled templates are written in Russian. When the user's language is not
Russian, translate every copied human-readable template and diagram label into
the user's language immediately after initialization and before presenting or
continuing the package. Do not translate technical identifiers or contracts.

Let the initializer allocate the number and title in the project's package root. Continue an existing package in place. Before editing a saved package after material input changes, follow the [continuation preflight](package-contract.md#продолжение-прогона).

## Enforce the design-only boundary

During a Council run, allow read-only discovery and writes inside the
Architecture Package. Do not modify production code, tests, infrastructure,
data, deployments, or external systems. Do not execute a spike, benchmark,
migration rehearsal, or active security test unless the user separately
authorizes that exact action.

The skill does not broaden the permissions granted by the user's request.

## Orchestrate the Council

Use the stages and gates selected by protocol §3.2. The detailed stage procedures are in §7.

For L2-L3, require a bounded solution-space map and an independent challenger.
Separate user outcomes, environment facts, explicit constraints, preferences and
implementation hypotheses. Preserve original wording and provenance. A mentioned
technology is not automatically mandatory; an explicit requirement needs no magic
keyword. Before deep work, clarify ambiguous constraints that exclude major
families: what need do they protect and which part of the solution do they cover?
After the reliability intake, compare conditional interpretations of implementation constraints read-only; never
silently weaken a prohibition or choose/execute a dependent solution without
confirmation. Do not re-ask settled constraints.

Derive the necessary functions from this task, not a fixed domain-specific list.
Explore whole ready-made solutions, configuration, composition with small adapters,
custom implementation and elimination of unnecessary components. Investigate real
available mechanisms for relevant families, with primary evidence. These are search
lenses, not a quota or permission to install. Give materially different families a
comparable first assessment before deep experiments: fit, reuse, custom work,
critical unknown and cheapest check. A name in the map is not enough. Compare
outcomes and invariants rather than demanding one candidate's internal contract
from every alternative. Revisit the family choice before expensive continuation;
sunk effort is not a reason to persist and rejecting on cost need not prove
technical impossibility. Keep this in the existing Charter and options map.

Before a component limitation becomes a proposed scope restriction, check whether
that component must perform the affected function. Consider useful combinations
of already discovered capabilities and their compatibility costs. Make the decisive
tradeoff explicit: user priority, evidence-based consequence, or reversible author
preference. Do not turn a preferred recovery or operating policy into a requirement.

Use the evidence sufficiency rules in protocol Stage 4, subsection 4.2: documented capabilities,
environment assumptions and future implementation acceptance are different claims.
Apply its [verification and acceptance rules](protocol.md#проверки-и-приёмка)
when writing requirements, plans and task cards: source-backed facts stay inputs;
checks cover new behavior or a concrete unresolved claim. Reuse one applicable
result across requirements and stages. Additional conditions or reruns need a
distinct outcome, failure mode or a relevant change that can invalidate it.
An unrun integration test is not automatically a design blocker. Before blocking,
name the decision-changing unknown and the smallest dependent scope; continue
independent discovery. Continue conditional design only after the reliability intake permits it. Preserve genuine no-go gates and never
claim runtime readiness from documentation or an accepted risk.

Use independent agents for the initial specialist conclusions, Solution Space
Challenge, Alternative Architect, Arbiter, and Red Team when agent delegation is
available and allowed. Give the challenger original user statements, requirements with constraint
provenance, and specialist findings, but hide the preferred candidate. Ask it to
challenge the framing itself, unsupported exclusions and restrictions applied
to the whole solution when they concern only one function. Record stable `actor_id`,
role, input revision/hash, section link, and gate result in `evidence/council-findings.md`.
For L1 follow the explicit reduced profile in protocol section 3.2: no mandatory
Solution Space Challenge, Preliminary Arbitration, or Red Team. Its Coverage
status is `NOT_APPLICABLE_L1`; an independent final Arbiter remains required.

For each completed role, add one `AC:ROLE_RUNS` row with its stable `run_id`,
actual actor, role, exact input revision/hash, output, gate result and real
start/completion timestamps. Do not infer timestamps or duplicate the same run
in coverage or review tables. On continuation, keep only runs supporting the
current revision, rerun affected roles, and follow
[package-contract.md](package-contract.md#продолжение-прогона).

Never let one actor combine:

- Solution Architect and Alternative Architect;
- Solution Architect and Solution Space Challenger;
- architecture authorship or any specialist role with Red Team;
- author, specialist, Solution Space Challenger, Alternative Architect, or Red Team with Arbiter.

If concurrent agent slots are unavailable, run a fresh independent actor later
rather than merging incompatible roles. If independence cannot be established,
mark the gate `BLOCKED` or record a revision-scoped human waiver using `AC:WAIVERS`; never manufacture
evidence of independence.

Agents provide evidence and recommendations. They do not vote. The Arbiter maps
trade-offs to the business goal and mandatory requirements, asks conflicting
roles for targeted responses when useful, and escalates business choices or risk
acceptance to a human.

For L2-L3, do not ask the user to choose between technical approaches until
Solution Space Coverage is `PASS`. For L1 use `NOT_APPLICABLE_L1` and state
the rationale and limits of the compact comparison. A requirement or authority clarification may happen earlier,
but mark it `NOT_APPLICABLE_REQUIREMENT_CLARIFICATION` instead of presenting it
as a complete architecture choice.

When the user or Red Team proposes a materially distinct, potentially viable
family that was derivable from existing requirements and was neither mapped nor
excluded with evidence, record `MISSED_SOLUTION_FAMILY` with its real source.
Set the coverage gate to `REWORK`, supersede the dependent preliminary decision,
run targeted specialist and independent challenge passes, then arbitrate again.
Treat an option enabled only by a new requirement, permission, or private fact as
an input change rather than falsely labeling it a search failure.

## Maintain package quality

Lead the charter with the user’s journey and observable outcomes. Show the applicable interface and its significant states. Keep each product question, its answer and its status in one Q row in the charter, including after closure. Keep partial answers open. Apply the resulting rule in the requirements, referencing the Q. Put classification after the product narrative.

Use the [diagram matrix](package-contract.md#диаграммы-по-уровням). When the technical overview applies, place it first. Draw independently launched units, stores and external systems with their actual interfaces. Fold in-process modules into the unit that runs them. Link each charter scenario to its own sequence diagram. Review its actual messages from trigger through material branches to the observable result, including asynchronous completion.

Then show lifecycle where significant, data models and interface contracts. Show the first runnable slice, including configuration, framework wiring and ownership of connections or background workers. Record the rationale, alternative and consequence of material decisions. See [C4 views](https://c4model.com/diagrams), [arc42 runtime scenarios](https://docs.arc42.org/section-6/) and [architecture decisions](https://docs.arc42.org/section-9/).

Write the target design for a developer preparing to implement it. Open with what runs, who owns state and the decision that shapes the implementation. Give each section a concrete subject such as startup, an interface, an entity or a recovery rule. Use numbered steps for an ordered procedure, short bullets for independent rules and narrow tables for comparable values. Split a table cell that needs several sentences into a subsection. Keep exact identifiers, units, defaults, state transitions and failure conditions. State each rule once at its owner and link to it from other sections. During editing, remove template prompts, repeated diagram narration and duplicated requirements or rollout instructions.

Organize delivery into two parts: the ordered production launch procedure, then acceptance tests and the release decision each result supports. Keep task details in their canonical implementation view. At handoff reconcile the arbiter recommendation with actual review validation and open role gates. State the affected scope and conditions in the README and final message. A failed gate precludes declaring that scope ready.

Use the README template and protocol §13 to write for the owner deciding what to hand to development. Aim for 200–350 words or less when the decision is simple. Use the goal, an example and the decisive tradeoff to explain the recommendation. Link to documents by their visible titles.

Present only product choices that affect the current handoff, with enough context and consequences to answer them here. Link to the corresponding Q row. Record incoming product answers in that row. Reserve `AC:HUMAN_REVIEW` for the owner’s decision on the package revision.

End with the exact scope ready for handoff and a direct request to approve it or resolve the blocker. Distinguish prerequisites to start development from checks needed for a pilot or release. When the owner already decided this revision, state that decision and the next authorized action.

On continuation, update the current README. When revising a sectioned package with a legacy decision brief, move the current decision into README, update links and remove the duplicate. Leave untouched legacy packages valid.

- Write each fact, rationale, risk and status once in its canonical document;
  elsewhere use a descriptive link. Prefer dense tables and bounded lists over
  repeated prose. Delete empty headings and inapplicable scaffold.
- Do not create a file merely because a function is independently validated.
  Validate stable sections by marker, metadata and provenance. Split a section
  into a file only for a different lifecycle/owner, a large raw result, or external handoff.
- Keep requirements atomic and preserve the full chain: source -> requirement ->
  architecture/ADR -> delivery increment -> verification -> production signal.
- When the feature introduces or changes persisted, exchanged, cached, or derived
  data, include a bounded reviewable data model in `solution-architecture.md`.
  Cover the affected entities, value objects or messages; important fields and
  types/optionality; identifiers, uniqueness and indexes; relationships and
  cardinality; ownership, invariants and states; sensitivity, retention and
  schema evolution where relevant. Add an inline Mermaid data diagram: use
  `erDiagram` for entities and cardinalities, or `classDiagram` when DTOs,
  messages, value objects, or document structures are the clearer model. Keep a
  compact table beside it for types, nullability, indexes, constraints, retention,
  and evolution details that the diagram cannot express precisely. Match detail
  to design maturity and mark unknowns instead of inventing fields. If there is
  no data-model change, state that briefly and link the relevant current model;
  no new diagram is required. Do not create a separate model file by default.
- Keep current state, target state, and evolution path separate.
- Distinguish facts, inferences, assumptions, recommendations, and unknowns.
- Give every unresolved risk, assumption, condition, or blocker an owner and a
  verification or decision path.
- Put Mermaid diagrams inline in fenced `mermaid` blocks in the relevant Markdown
  document. Keep diagram metadata and architecture revision inside the block.
  Research-only illustrations in evidence may use `%% ac_kind: research`; they
  cannot replace normative diagrams (see package contract).
  Assume the user's editor renders Mermaid through its plugin; do not require
  separate .mmd files, SVG/PNG export, screenshots, or a renderer installation.
  Lack of preview in this session is not a gate or evidence gap. Report actual
  syntax/content problems if found; do not claim a visual check you did not do.
- Never turn `NO-GO`, `BLOCKED`, or `REWORK_REQUIRED` into a conditional pass.
- Do not treat two variants inside one unchallenged technical frame as adequate
  solution-space coverage.

After discovery, new requirements/facts, or a changed candidate, recheck the
classification, hard triggers, roles, and required evidence. Update the package
profile if needed; never blindly refresh the digest. After that review and the
last edit to Charter, Requirements, or Context/Dossier, run:

```bash
python3 <skill-dir>/scripts/record_classification.py <package-directory>
```

Before Human Review, validate the candidate first. Read the saved package
through its project binding. When the CLI requires a local snapshot, preserve
the Markdown and frontmatter exactly as read. Use the package's actual level,
context, language and roles in both commands below:

```bash
python3 <skill-dir>/scripts/validate_package.py <package-directory> \
  --level L2 \
  --context brownfield \
  --language ru \
  --roles domain_architect,implementation_maintainability \
  --phase review --validation-candidate
```

Resolve candidate errors before recording PASS. A successful candidate is not
handoff readiness. After it succeeds, update Council Review for the current
`architecture_revision`: set `package_validation_status: PASS` and replace
`AC:PACKAGE_VALIDATION` with one current result row. Record the revision and
command, errors, open gates, warnings/manual limits and status according to the
[package contract](package-contract.md). Do not invent a successful result.

Then run the ordinary review check without `--validation-candidate`:

```bash
python3 <skill-dir>/scripts/validate_package.py <package-directory> \
  --level L2 \
  --context brownfield \
  --language ru \
  --roles domain_architect,implementation_maintainability \
  --phase review
```

After saving the result row, read back the persisted documents for the review
command. If the editor changes the serialization, validate what it saved.
Keep structural diagnostics distinct from open design or integration gates.
Report a failed candidate against its actual revision and command. A run on a
rewritten diagnostic copy cannot certify the saved package.

Resolve any review errors before handoff. If corrections change the validated
package, repeat candidate → record the current result → review.

Use `--phase draft` for an incomplete or BLOCKED package; its success is not
readiness for handoff. A documented waiver produces a warning, not fake
independence.

Keep warnings and actual evidence gaps in the current validation result.
Native editor rendering of inline Mermaid is
the assumed display path, not an additional verification task for the user.

## Keep continuation bounded

For new research and continuation, use protocol §10 for the decision affected, evidence budget, stop conditions and grouping of experiments. Apply the reliability intake before comparing mechanisms for failure handling.

Keep README as the current decision, basic package navigation, and next gate.
Keep risks and assumptions in requirements-and-risks.md, and the current-to-target path,
rollout and rollback in rollout-and-acceptance.md. After material input changes, update
affected normative documents and classification together and remove obsolete
prose from the current package. Keep one current section per role in Council
Review; repository history, not versioned files in `evidence/`, preserves older
iterations. Separate evidence is allowed only for a large raw result, an
unrecoverable external input, or an independently approved record that the
current decision links directly. Never store package archives, backup copies,
`revision-impact.md`, versioned Council Reviews, or unlinked scratch reviews in
`evidence/`. Validate changed artifacts during work and run the full applicable
check before handoff; repeat only for new changes or concerns.

## Finish the design run

End with a concise, self-contained summary in the user's language that states:

- the Council recommendation and design maturity;
- the exact package path and architecture revision;
- blockers, conditions, and evidence gaps;
- that `human_review_status` is `AWAITING_HUMAN_REVIEW` unless a human has
  explicitly reviewed this revision;
- the concrete decision or next action relevant now; implementation still
  requires an actual user command, not architecture approval alone. Preserve
  any already granted execution scope; do not request the same command again.

Default to one link to the current decision and the one relevant decision or
next action, normally within 120 words. Explain status in ordinary language;
do not recite every metadata field or list every possible action. Link extra
documents only when requested or necessary for that decision. The user may
answer in chat; record their answer and source yourself without inventing approval.

An approved revision can still be reviewed elsewhere. Any material change to
requirements, architecture, or evidence creates a new revision and returns the
package to Human Review. When implementation preparation is requested, select the [task destination](../SKILL.md#task-output).

## Package navigation

Every reference to another package document must be a clickable relative Markdown
link with a descriptive label, including prose, tables, briefs, ADRs and evidence.
Resolve paths from the referring document (`../requirements-and-risks.md` inside evidence).
Link specific requirements, findings and sections to existing anchors; add stable
explicit anchors when needed. Plain filenames, backticked paths and bare IDs do
not replace navigation links. Keep machine-readable fields and code syntax
unchanged; provide navigation in the surrounding Markdown. Link only artifacts
that exist in the selected package profile; describe absent optional artifacts as
not applicable. Check local link targets and anchors before handoff.
