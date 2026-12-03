---
architecture_revision: "{{REVISION}}"
feature: "{{FEATURE_NAME}}"
stage: requirements
status: "{{DRAFT|PASS|REWORK|BLOCKED}}"
owner: "{{OWNER}}"
artifact_language: "{{USER_LANGUAGE}}"
updated_at: "{{YYYY-MM-DD}}"
---

# Требования, риски и допущения

Для каждого требования укажи приоритет, происхождение, источник/владельца,
статус согласования и проверяемый критерий. Разделяй `BR`, `FR`, `QA`, `INV`, `CON`,
`TR`; не превращай предпочтение
или гипотезу реализации в обязательное ограничение. Известное документированное
поведение — исходный факт со ссылкой. Приёмка относится к новой/изменённой работе;
не создавай требование повторно доказать неизменённый контракт зависимости.
Статус согласования: `согласовано`, `нужно согласование` или `отклонено` с
источником фактического решения. Не объявляй производное или предложенное
поведение согласованным без решения уполномоченного владельца.

Сначала опиши пользовательские результаты и предметные правила, затем применимые технические обязательства. В критерии продуктового требования укажи, что увидит человек. Согласованное правило и спорный пограничный случай оформляй так, чтобы у каждого был собственный статус.

## BR-001: {{TITLE}}

- Приоритет / происхождение: `{{MUST|SHOULD|MAY}}` / `{{stated|discovered|derived|proposed}}`
- Источник / владелец: {{SOURCE_AND_OWNER}}
- Согласование: {{AGREEMENT_STATUS_AND_DECISION_SOURCE}}
- Формулировка: {{ATOMIC_REQUIREMENT}}
- Приёмка: {{MEASURABLE_CRITERION}}

## FR-001: {{TITLE}}

- Приоритет / происхождение: `{{MUST|SHOULD|MAY}}` / `{{stated|discovered|derived|proposed}}`
- Источник / владелец: {{SOURCE_AND_OWNER}}
- Согласование: {{AGREEMENT_STATUS_AND_DECISION_SOURCE}}
- Формулировка: {{ATOMIC_REQUIREMENT}}
- Приёмка: {{MEASURABLE_CRITERION}}

{{ADD_QA_INV_CON_TR_SECTIONS_ONLY_WHEN_THEY_EXIST_USING_THE_SAME_COMPACT_SHAPE}}

## Риски, допущения и условия

| ID | Тип | Формулировка и последствие | Владелец | Проверка/меры снижения риска | Статус |
|---|---|---|---|---|---|
| {{RISK_OR_ASM_OR_COND_ID}} | {{RISK|ASSUMPTION|CONDITION}} | {{ITEM_AND_IMPACT}} | {{OWNER}} | {{EVIDENCE_OR_ACTION}} | {{OPEN|VALIDATED|MITIGATED|ACCEPTED|CLOSED}} |

## Матрица трассировки

<!-- AC:TRACEABILITY -->

| BR | Требование | SCN | Архитектура/ADR | INC | VER | SIG |
|---|---|---|---|---|---|---|
| {{BR_ID_OR_NA}} | {{REQUIREMENT_ID_OR_LINK}} | {{SCN_ID_OR_NA}} | {{TARGET_OR_ADR_LINK_OR_NA}} | {{INC_ID_OR_NA}} | {{VER_ID_OR_NA}} | {{SIG_ID_OR_NA}} |

Неприменимая связь: `N/A; reason=...; owner=...`.

## Итог проверки

{{PASS_REWORK_OR_BLOCKED_WITH_ONLY_MATERIAL_GAPS}}
