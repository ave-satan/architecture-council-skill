---
feature: "{{FEATURE_NAME}}"
package_format: sectioned-v2
slug: "{{FEATURE_SLUG}}"
council_recommendation: "{{ACCEPTED|ACCEPTED_WITH_CONDITIONS|REWORK_REQUIRED|REJECTED|BLOCKED|ESCALATED}}"
design_maturity: "{{DESIGN_CANDIDATE|EVIDENCE_AUTHORIZED|IMPLEMENTATION_READY|NOT_READY}}"
human_review_status: "{{AWAITING_HUMAN_REVIEW|CHANGES_REQUESTED|APPROVED|REJECTED|ON_HOLD}}"
implementation_start: "NOT_REQUESTED"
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

## Что нужно решить тебе

{{FOR_EACH_OPEN_OWNER_CHOICE_GIVE_A_CONCRETE_CASE_RECOMMENDATION_AND_CONSEQUENCES_OR_STATE_NO_OPEN_QUESTIONS}}

<!-- AC:HUMAN_REVIEW -->

| Дата / кто | Ревизия | Решение и условия | Источник |
|---|---|---|---|
| {{DATE_AND_OWNER_OR_PENDING}} | {{REVISION}} | {{ACTUAL_DECISION_OR_PENDING}} | {{MESSAGE_OR_LINK_OR_PENDING}} |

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

{{HANDOFF_SCOPE_BASED_ON_ARBITER_AND_ACTUAL_REVIEW_VALIDATION_WITH_BLOCKERS_AND_OWNERS}}

<!-- AC:README:implementation -->

{{ONE_DECISION_QUESTION_NAMING_THE_EXACT_SCOPE_OR_ALREADY_AUTHORIZED_NEXT_STEP}}
