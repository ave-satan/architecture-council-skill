---
architecture_revision: "{{REVISION}}"
feature: "{{FEATURE_NAME}}"
artifact: target_architecture
revision: "{{REVISION}}"
status: "{{DRAFT|CANDIDATE|ACCEPTED|SUPERSEDED}}"
owner: solution_architect
artifact_language: "{{USER_LANGUAGE}}"
updated_at: "{{YYYY-MM-DD}}"
---

# Архитектура решения

{{SHORT_DESIGN_SUMMARY_RUNTIME_UNITS_STATE_OWNER_AND_KEY_DESIGN_CHOICE}}

Границы решения и цели — {{LINK_TO_CHARTER_AND_RELEVANT_REQUIREMENTS}}.

## Техническая архитектура

Для L1 раздел нужен, если обзор помогает понять границы запуска или внешние связи. Один самостоятельно запускаемый компонент приложения — один узел. Для одного приложения оставь `app`. Если API и обработчик фоновых задач запускаются отдельно, покажи `api` и `worker`. Фоновый обработчик внутри процесса входит в его узел. Добавь фактические внешние сервисы, отдельно работающие хранилища и брокеры. Подпиши связи протоколом или интерфейсом. Действия пользователя и шаги обработки покажи в следующей схеме.

```mermaid
%% ac_id: target-container
%% ac_state: target
%% ac_purpose: обзор целевой архитектуры {{FEATURE_NAME}}
%% ac_scope: {{SCOPE}}
%% ac_legend: стрелка показывает направление технического вызова или передачи данных
%% ac_revision: {{REVISION}}
%% ac_normative: solution-architecture.md
flowchart LR
    app["app"]
```

<a id="scn-001"></a>
## SCN-001 — {{NAME}}

```mermaid
%% ac_id: scn-001-flow
%% ac_state: target
%% ac_purpose: взаимодействие систем в сценарии SCN-001
%% ac_scope: SCN-001
%% ac_legend: сплошная стрелка — запрос, пунктирная — ответ
%% ac_revision: {{REVISION}}
%% ac_normative: solution-architecture.md
sequenceDiagram
    actor User as {{ACTOR}}
    participant App as app
    participant Service as {{SERVICE}}
    User->>App: {{TRIGGER}}
    App->>Service: {{OPERATION_AND_INPUT}}
    alt {{SUCCESS_CONDITION}}
        Service-->>App: {{RESULT}}
        App-->>User: {{VISIBLE_SUCCESS}}
    else {{ALTERNATE_CONDITION}}
        Service-->>App: {{ERROR_OR_ALTERNATE_RESULT}}
        App-->>User: {{VISIBLE_ALTERNATE_OUTCOME}}
    end
```

Повтори раздел для каждого сценария из устава. Подставь номер в заголовок, якорь, ссылку из устава и `ac_id`. Оставь участников, вызовы и ветви, которые есть в сценарии. Используй те же имена систем, что и в остальном описании. Подпиши каждое существенное сообщение операцией, событием или результатом. Для каждой ветви покажи, кто получает итог и что меняется. При асинхронном выполнении различай принятие запроса и его завершение. Укажи, как участник узнаёт итог. Покажи параллельность, ожидание и повтор, когда они влияют на результат.

## Как запускается приложение

1. {{ENTRY_POINT_FRAMEWORK_AND_REQUIRED_CONFIGURATION}}
2. {{RESOURCE_OWNERS_CONNECTIONS_OR_BACKGROUND_WORK_AND_SHUTDOWN}}
3. {{FIRST_RUNNABLE_SLICE_AND_OBSERVABLE_RESULT}}

Расставь шаги в фактическом порядке запуска. Операционные команды выпуска помести в план запуска.

## Компоненты и контракты

### {{INTERFACE_OR_EVENT_NAME}}

{{CALLER_PROVIDER_OPERATION_AND_RESPONSIBILITY}}

- **Вход** — {{INPUT_AND_PRECONDITIONS}}.
- **Результат** — {{OUTPUT_OR_SIDE_EFFECT}}.
- **Ошибки** — {{FAILURE_AND_CALLER_ACTION}}.

Если на вызывающую сторону влияют порядок сообщений, повтор или совместимость версий, опиши правило рядом с этим контрактом. Сошлись на требование по его ID.

## Модель данных

### {{ENTITY_OR_MESSAGE}}

{{PURPOSE_OWNER_AND_RELEVANT_REQUIREMENT}}

| Поле | Тип и обязательность | Ограничение |
|---|---|---|
| `{{FIELD}}` | {{TYPE_AND_NULLABILITY}} | {{KEY_INDEX_UNIQUENESS_OR_RULE}} |

Укажи кратко связи и кардинальность. Для значимых состояний запиши переход в форме «событие → новое состояние → побочный эффект». Здесь же укажи срок хранения, чувствительность данных и правила изменения формата, если они существенны.

```mermaid
%% ac_id: data-model
%% ac_state: target
%% ac_purpose: показать затронутые сущности данных и их связи
%% ac_scope: {{DATA_MODEL_SCOPE}}
%% ac_legend: связь показывает кардинальность целевой модели
%% ac_revision: {{REVISION}}
%% ac_normative: solution-architecture.md
erDiagram
    {{ENTITY_A}} ||--o{ {{ENTITY_B}} : "{{RELATION}}"
```

Для DTO, сообщений, объектов-значений или моделей документов замени `erDiagram`
на `classDiagram`. Если модель данных не меняется, удали схему и таблицу,
зафиксируй отсутствие изменений и дай ссылку на актуальную текущую модель.

## Гарантии и восстановление

Выбери правила, от которых зависит корректность реализации. Для каждого укажи условие, действие системы и наблюдаемый результат. Сохрани существенные границы транзакций, проверки доступа, численные пределы производительности и эксплуатации.

| Условие или отказ | Действие системы | Как проверить результат |
|---|---|---|
| {{CONDITION}} | {{RECOVERY_OR_SAFE_STOP}} | {{OBSERVABLE_RESULT_OR_VER_SIG_LINK}} |

## Реализация и основания

- Существенное решение: {{CONTEXT_CHOSEN_OPTION_DECISIVE_ALTERNATIVE_AND_CONSEQUENCES}}
- Изменения / переиспользование / новые зависимости: {{BOUNDED_CHANGES_AND_JUSTIFICATION}}
- Переход, выпуск и откат: [План запуска и приёмки](rollout-and-acceptance.md)
- Риски и допущения: [Требования, риски и допущения](requirements-and-risks.md)
- ADR только для самостоятельных решений: {{ADR_LINKS_OR_NONE}}
- Блокирующие неизвестные и влияние на готовность: {{EVIDENCE_STATUS_AND_LINKS}}
