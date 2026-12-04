---
feature: "{{FEATURE_NAME}}"
artifact: implementation_plan
architecture_revision: "{{REVISION}}"
human_review_status: "{{AWAITING_HUMAN_REVIEW|CHANGES_REQUESTED|APPROVED|REJECTED|ON_HOLD}}"
code_revision: "{{COMMIT_OR_SNAPSHOT}}"
task_source: markdown
task_type_labels: "Продуктовая, Техническая"
artifact_language: "{{USER_LANGUAGE}}"
updated_at: "{{YYYY-MM-DD}}"
---

# Порядок работ и задачи

В колонке «Тип задачи» выбери одно значение: «Продуктовая» или «Техническая». Для технической задачи назови потребителя результата. В каждой карточке опиши конкретное изменение и нужные входы.

<!-- AC:IMPLEMENTATION_TASKS -->

| Задача | Тип задачи | Инкремент | Требования | Зависимости | Статус | Блокер | Приёмка | Проверка | Результат |
|---|---|---|---|---|---|---|---|---|---|
| [TASK-001 — {{NAME}}](#task-001) | {{TASK_TYPE}} | [INC-001](rollout-and-acceptance.md) | [{{REQ_IDS}}](requirements-and-risks.md) | — | {{TASK_STATUS}} | {{REASON_OR_DASH}} | {{TESTABLE_RESULT}} | [{{VER_IDS}}](rollout-and-acceptance.md) | {{LINK_OR_DASH}} |

<a id="task-001"></a>
## TASK-001 — {{NAME}}

{{BOUNDED_SCOPE_INPUTS_AND_NON_GOALS_NEEDED_TO_START_WITHOUT_CHAT_HISTORY}}

Критерий приёмки укажи один раз в колонке «Приёмка». Если подробный критерий
уже задан в требовании или карточке, дай в колонке ссылку на него.
