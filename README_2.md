# Самоварный аэростат «Пыхтун»

Проект №10 практической работы «Безумное средство передвижения», стихия - воздух.
Тепловой аэростат с пузатым латунным самоваром вместо гондолы: летает на пару, ковыляет по земле на самоварных ножках, заваривает чай и не умеет плавать.

| Роль | Участник |
|---|---|
| A - автор ТЗ и тестов | Крашенинников М.В (№10) |
| B - ревьюер | Клинный А.И (№9) |
| C - ревьюер | Гурьянов М.С (№5) |
| ! - независимый разработчик | Гурьянов М.С (№5) |
| D - разработчик | Резниченко И.А (№16) |

Требования к аппарату - в [SPEC.md](SPEC.md), тест-кейсы - в [TEST_CASES.md](TEST_CASES.md).

## Что нужно

Python 3. Внешних зависимостей нет, используется только стандартная библиотека.
Тесты запускались на Python 3.11, 3.12 и 3.13.

## Структура

```
.
├── samovar_balloon.py        # реализация: SamovarBalloon и исключения
├── tests/
│   └── test_samovar_balloon.py
├── SPEC.md                   # ТЗ
├── TEST_CASES.md             # Test Case Specification
├── BUGREPORT.md              # вопросы разработчика к ТЗ и тестам
├── ACCEPTANCE.md, FIXES.md
├── DEMO.md, PRESENTATION.md  # материалы к защите
└── README.md
└── docs/pyhtun.svg
```

## Запуск тестов

Из корня репозитория:

```bash
python -m unittest discover -s tests -v
```

На Windows, если `python` не найден, то же самое через `py`:

```powershell
py -m unittest discover -s tests -v
```

В конце должно получиться (время может отличаться):

```
Ran 36 tests in 0.003s

OK
```

Пара моментов, на которых легко споткнуться:

- запускать нужно именно из корня: модуль `samovar_balloon.py` лежит там, и `python -m` добавляет текущую папку в `sys.path`;
- `python -m unittest` без `discover -s tests` может не найти тесты (без `tests/__init__.py` будет `NO TESTS RAN`);
- `python tests/test_samovar_balloon.py` тоже не сработает: Python ищет модуль внутри `tests/` и падает с `ModuleNotFoundError`.

## Пример

```python
from samovar_balloon import SamovarBalloon, SamovarOutOfSteam

samovar = SamovarBalloon("Пыхтун", mass_kg=150, balloon_volume_m3=800,
                         max_speed_kmh=40)
samovar.move(20, "air")        # 0.5 ч, пар 60, аппарат в воздухе
samovar.can_overcome("wall")   # True: стену перелетают уже в воздухе
samovar.move(4, "ground")      # 0.4 ч, пар 48, посадка
samovar.brew_tea(4)            # пар 28

try:
    samovar.move(15, "air")
except SamovarOutOfSteam as error:
    print(error.required, error.available)   # 30.0 28.0
```

Подробный прогон с выводом - в [DEMO.md](DEMO.md).

## Вопросы к ТЗ и тестам

Все, что при реализации оказалось неоднозначным, записано в [BUGREPORT.md](BUGREPORT.md) вместе с тем, как это сделано в коде сейчас. Тесты и SPEC разработчиком не менялись.
