# Формат дизайну набору задач

Маніфест `tasks.yaml` містить запис для кожної задачі з такими полями:

| Поле | Значення |
|---|---|
| `id` | Ідентифікатор задачі |
| `name` | Назва задачі |
| `label` | Розмітка: `sequential` або `parallelizable` |
| `bug_count` | Кількість багів |
| `conflicting_edits` | Чи є навмисно конфліктні правки |
| `definition_of_done` | Умови завершення: проходять усі видимі й приховані цільові тести, а раніше успішні тести не ламаються |
| `repository` | Репозиторій задачі |

Таблиця набору з 16 задач:

| id | назва | розмітка | кількість багів | конфліктні правки | Definition of Done | репозиторій |
|---|---|---|---|---|---|---|
| task-01 | sales_report (звіт із продажів, 4 каскадні баги) | sequential | 4 | ні | Проходять усі видимі й приховані тести в `dod/`, раніше успішні тести не ламаються | `tasks/task-01/repo/` |
| task-02 |  | sequential |  |  |  |  |
| task-03 |  | sequential |  |  |  |  |
| task-04 |  | sequential |  |  |  |  |
| task-05 |  | sequential |  |  |  |  |
| task-06 |  | sequential |  |  |  |  |
| task-07 |  | sequential |  |  |  |  |
| task-08 |  | sequential |  |  |  |  |
| task-09 | toolkit (4 незалежні модулі утиліт) | parallelizable | 4 | ні | Проходять усі видимі й приховані тести в `dod/`, раніше успішні тести не ламаються | `tasks/task-09/repo/` |
| task-10 |  | parallelizable |  |  |  |  |
| task-11 |  | parallelizable |  |  |  |  |
| task-12 |  | parallelizable |  |  |  |  |
| task-13 |  | parallelizable |  |  |  |  |
| task-14 |  | parallelizable |  |  |  |  |
| task-15 |  | parallelizable |  |  |  |  |
| task-16 |  | parallelizable |  |  |  |  |
