---
feature: "{{FEATURE_NAME}}"
artifact: implementation_plan
architecture_revision: "{{REVISION}}"
human_review_status: "{{AWAITING_HUMAN_REVIEW|CHANGES_REQUESTED|APPROVED|REJECTED|ON_HOLD}}"
implementation_start: "NOT_REQUESTED"
code_revision: "{{COMMIT_OR_SNAPSHOT}}"
task_source: markdown
artifact_language: "{{USER_LANGUAGE}}"
updated_at: "{{YYYY-MM-DD}}"
---

# Порядок работ и задачи

Файл объединяет передачу в реализацию и индекс задач. Он не разрешает менять
проект без фактической команды пользователя.

Приёмка описывает результат работы задачи; известные контракты входят во
входные данные со ссылкой. Переиспользуй VER и подтверждающие результаты между задачами. Для новой
проверки укажи непокрытый результат, для повтора — изменение, влияющее на него.

## Граница запуска

В режиме Markdown укажи тип перед ссылкой на задачу: «Продуктовая» или «Техническая».
В режиме TaskNotes укажи тип в карточке. Для технической задачи назови
потребителя результата. В каждой карточке опиши конкретные изменения приложения.

| Источник согласования | Разрешённая работа | Ближайшая работа | Проверки | Блокеры/исключения |
|---|---|---|---|---|
| {{APPROVAL_OR_OPEN}} | {{ACTUAL_USER_AUTHORIZED_SCOPE_OR_NOT_AUTHORIZED}} | {{TASK_ID}} | {{VER_IDS}} | {{ITEMS_OR_NONE}} |

При выборе TaskNotes установи `task_source: tasknotes`, замени таблицу задач ниже
одной колонкой «Карточка» со ссылками вида
`[TASK-001](obsidian://open?vault=Product&file=Tasks%2FTASK-001.md)` и убери
локальный раздел карточки. Статус, критерии, зависимости и результаты веди в TaskNotes.

<!-- AC:IMPLEMENTATION_TASKS -->

| Задача | Инкремент | Требования | Зависимости | Статус | Блокер | Приёмка | Проверка | Результат |
|---|---|---|---|---|---|---|---|---|
| [TASK-001 — {{NAME}}](#task-001) | [INC-001](rollout-and-acceptance.md) | [{{REQ_IDS}}](requirements-and-risks.md) | — | {{PLANNED|READY|BLOCKED|IN_PROGRESS|DONE|CANCELLED}} | {{REASON_OR_DASH}} | {{TESTABLE_RESULT}} | [{{VER_IDS}}](rollout-and-acceptance.md) | {{LINK_OR_DASH}} |

<a id="task-001"></a>
## TASK-001 — {{NAME}}

{{BOUNDED_SCOPE_INPUTS_AND_NON_GOALS_NEEDED_TO_START_WITHOUT_CHAT_HISTORY}}

Критерий приёмки укажи один раз в колонке «Приёмка». Если подробный критерий
уже задан в требовании или карточке, дай в колонке ссылку на него.
