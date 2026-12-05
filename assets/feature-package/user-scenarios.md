---
architecture_revision: "{{REVISION}}"
feature: "{{FEATURE_NAME}}"
stage: intake
readiness: "{{DRAFT|READY|READY_WITH_ASSUMPTIONS|BLOCKED}}"
level: "{{L0|L1|L2|L3}}"
context: "{{greenfield|brownfield}}"
selected_roles: ["{{ROLE_ID}}"]
classification_basis_sha256: "{{RECORD_AFTER_CLASSIFICATION_REVIEW}}"
owner: "{{OWNER}}"
artifact_language: "{{USER_LANGUAGE}}"
updated_at: "{{YYYY-MM-DD}}"
---

# Цель и пользовательские сценарии

## Пользовательский путь

{{ACTOR_GOAL_TRIGGER_AND_VISIBLE_SUCCESS}}

| Шаг / функция | Действие пользователя | Ответ системы и следующий шаг |
|---|---|---|
| {{ACTION_AND_OBJECT}} | {{USER_STEP}} | {{VISIBLE_RESULT}} |

Назови шаг так, как его сформулировал бы пользователь: «Отправить сообщение»,
«Загрузить документ». Свяжи шаги в сценарий и покажи результат каждого действия.

## Задача и результат

- Проблема / источник: {{PROBLEM_AND_EVIDENCE}}
- Пользователи: {{ACTORS_AND_NEEDS}}
- Наблюдаемый бизнес-результат: {{OUTCOME}}
- Метрика / цель / окно / владелец: {{SUCCESS_TARGET}}

## Сценарий SCN-001: {{NAME}}

{{ACTOR_TRIGGER_RELEVANT_JOURNEY_STEPS_ALTERNATE_PATH_AND_OBSERVABLE_OUTCOME}}

[Взаимодействие систем](solution-architecture.md#scn-001)

## Пользовательские интерфейсы

{{WHEN_PRESENT_ENTRY_POINT_CONTROLS_VISIBLE_STATES_ERROR_AND_RECOVERY_BY_STEP_OTHERWISE_OMIT_SECTION}}

## Границы фичи

| Включено | Исключено и почему |
|---|---|
| {{IN_SCOPE}} | {{OUT_OF_SCOPE_AND_REASON}} |

## Входные ограничения

| Формулировка / источник | Факт, ограничение, предпочтение или гипотеза | Защищаемая потребность / область | Статус или трактовки |
|---|---|---|---|
| {{STATEMENT_AND_SOURCE}} | {{TYPE}} | {{NEED_AND_SCOPE}} | {{CONFIRMED_OR_OPEN}} |

Требования, ожидания качества, риски и допущения ведутся в
[Требования, риски и допущения](requirements-and-risks.md), а не повторяются здесь.

## Вопросы, ответы и готовность

| ID | Вопрос / влияние | Ответ | Владелец / срок | Статус |
|---|---|---|---|---|
| <a id="q-001"></a>Q-001 | {{ONE_CHOICE_CONCRETE_CASE_RECOMMENDATION_AND_IMPACT}} | | {{OWNER_AND_DUE}} | {{OPEN|ASSUMED|CLOSED|BLOCKING}} |

- Готовность / заблокированная работа: `{{READY|READY_WITH_ASSUMPTIONS|BLOCKED}}` / {{SCOPE_OR_NONE}}
- Следующая стадия: {{STAGE}}

## Классификация

<!-- AC:CLASSIFICATION -->

| Уровень / контекст | Основание и жёсткие триггеры | Выбранные роли | Дополнительные основания | Итог |
|---|---|---|---|---|
| {{LEVEL}} / {{CONTEXT}} | {{RATIONALE_AND_TRIGGERS}} | {{ROLE_IDS}} | {{EVIDENCE_OR_NONE}} | {{PASS|REWORK|BLOCKED}} |
