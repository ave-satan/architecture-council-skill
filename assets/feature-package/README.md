---
feature: "{{FEATURE_NAME}}"
package_format: sectioned-v2
scenario_diagrams: per-scenario
slug: "{{FEATURE_SLUG}}"
council_recommendation: "{{ACCEPTED|ACCEPTED_WITH_CONDITIONS|REWORK_REQUIRED|REJECTED|BLOCKED|ESCALATED}}"
design_maturity: "{{DESIGN_CANDIDATE|EVIDENCE_AUTHORIZED|IMPLEMENTATION_READY|NOT_READY}}"
human_review_status: "{{AWAITING_HUMAN_REVIEW|CHANGES_REQUESTED|APPROVED|REJECTED|ON_HOLD}}"
level: "{{L0|L1|L2|L3}}"
architecture_revision: "{{REVISION}}"
decision_owner: "{{OWNER}}"
updated_at: "{{YYYY-MM-DD}}"
artifact_language: "{{USER_LANGUAGE}}"
---

# {{FEATURE_NAME}}

<!-- AC:README:summary -->

## Что делаем и зачем

{{USER_PROBLEM_AND_ONE_SCENARIO_FROM_ACTION_TO_OBSERVABLE_RESULT}}

## Что предлагаем

{{PROPOSED_BEHAVIOR_AND_WHY_THIS_APPROACH_FITS}}

{{WHAT_IS_VERIFIED_AND_MATERIAL_LIMITS_IN_TERMS_OF_USER_IMPACT}}

{{ONLY_IF_A_PRODUCT_CHOICE_BLOCKS_HANDOFF_LINK_ITS_Q_ROW_AND_EXPLAIN_OPTIONS_AND_IMPACT}}

## Решение владельца по ревизии

<!-- AC:HUMAN_REVIEW -->

| Дата / кто | Ревизия | Решение и условия | Источник |
|---|---|---|---|
| {{DATE_AND_OWNER_OR_PENDING}} | {{REVISION}} | {{ACTUAL_REVISION_DECISION_OR_PENDING_USE_APPROVED_FOR_CONFIRMED_APPROVAL}} | {{MESSAGE_OR_LINK_OR_PENDING}} |

<!-- AC:README:overview -->

## Документы

<!-- AC:README:reading -->

<!-- AC:README:documents -->

- [Цель и пользовательские сценарии](user-scenarios.md)
- {{CURRENT_SYSTEM_OR_SYSTEM_CONTEXT_LINK}}
- [Требования, риски и допущения](requirements-and-risks.md)
- [Архитектура решения](solution-architecture.md)
- [План запуска и приёмки](rollout-and-acceptance.md)
- [Выводы архитектурного комитета](evidence/council-findings.md)

<!-- AC:README:adrs -->

<!-- AC:README:interpretation -->

<!-- AC:README:next -->

## Что готово к передаче

{{SCOPE_READY_FOR_DEVELOPMENT_AND_ANY_BLOCKERS_WITH_OWNERS}}

{{SEPARATE_PILOT_OR_RELEASE_CONDITIONS_ONLY_IF_RELEVANT}}

<!-- AC:README:implementation -->

{{ASK_OWNER_DIRECTLY_FOR_THE_NEEDED_DECISION_ON_THIS_SCOPE_AND_REVISION_OR_STATE_ALREADY_RECORDED_DECISION_AND_NEXT_ACTION}}
