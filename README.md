# Архітектури мультиагентних систем на основі LLM

Моя курсова робота.

**Тема:** «Архітектури мультиагентних систем на основі LLM: одиночна модель, ієрархічні субагенти та автономний рій».

## Про що робота

Порівнюю три конфігурації на одній моделі й одному провайдері:

1. **Одиночний агент з тим самим набором інструментів.**
2. **Ієрархія:** оркестратор із 3 спеціалізованими субагентами, що працюють послідовно.
3. **Рій:** 3 рівноправні агенти зі спільною чергою задач і блокуванням файлів.

Контрольна умова — 3 незалежні спроби одного агента з тим самим сумарним бюджетом.

**Задачі:** 16 задач із власноруч внесеними багами в невеликих репозиторіях у Docker: 8 послідовних і 8 паралелізовних. Кожна має Definition of Done.

## Структура репозиторію

```text
README.md
pyproject.toml
Makefile
.env.example
.gitignore
harness/
  __init__.py
  llm/__init__.py
  tools/__init__.py
  agents/__init__.py
  metrics/__init__.py
  runner/__init__.py
tasks/
  task-01/ ... task-16/
    repo/
    TASK.md
    dod/
    reference/
prompts/
  v1/
results/
  raw/
  processed/
docker/
  Dockerfile.task
docs/
  design/
  decisions/
    ADR-001-one-model-one-provider.md
    ADR-002-no-agent-frameworks.md
    ADR-003-python-pytest-tasks.md
    ADR-004-dod-checked-by-harness.md
  architecture/
  tasks/
  protocol/
coursework-sources/sources/
  sources.md
  key-sources.md
  gaps.md
plan/
  plan.md
  preparation.md
  tasks-design.md
```

Збірка контейнера задачі: `docker build -f docker/Dockerfile.task --build-arg TASK_ID=task-01 .`. До образу копіюється лише `tasks/<TASK_ID>/repo/`; `reference/` до контейнера агента не потрапляє.

## Команди

- `make install` — встановлення пакета й залежностей.
- `make test` — запуск тестів.
- `make lint` — перевірка Ruff.
- `make task` — запуск задачі.
- `make run` — запуск експерименту.
- `make analyze` — аналіз результатів.

## Статус

- [x] Чернетка списку джерел
- [x] План роботи (`plan/plan.md`)
- [ ] Звірити всі посилання, авторів і DOI з першоджерелами
- [ ] Прочитати 5 ключових джерел
- [x] Уточнити дизайн експерименту
- [x] Створити каркас репозиторію практичної частини
- [ ] Створити 16 задач, тести й Definition of Done
- [ ] Реалізувати та перевірити експериментальне середовище

## Як я працюю

Усі зміни вношу тільки через pull request: один PR на одну задачу. Прямих комітів у `main` немає.
