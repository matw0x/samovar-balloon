# DEMO: «Пыхтун» в деле

Сценарий показа на защите: сначала прогон тестов, потом короткий полет самовара через публичный интерфейс. Занимает 3–4 минуты.

Подготовка: Python 3, терминал открыт в корне репозитория.

## 1. Тесты

```bash
python -m unittest discover -s tests -v
```

Ожидаемый хвост вывода на Python 3.13 (unittest идет по классам и методам в алфавитном порядке, поэтому последним печатается TC-36; в других версиях формат строк и время могут отличаться):

```
test_tc36_patch_intact_balloon_in_flight (test_samovar_balloon.TestStatusAndExceptions.test_tc36_patch_intact_balloon_in_flight)
TC-36. Regression BR-03: починка не сажает аппарат. ... ok

----------------------------------------------------------------------
Ran 36 tests in 0.003s

OK
```


## 2. Полет самовара

Код ниже сохранить как `demo.py` в корне репозитория (или вставить в интерактивный `python`, запущенный из корня) и запустить `python demo.py`.

```python
from samovar_balloon import SamovarBalloon, SamovarError

samovar = SamovarBalloon("Пыхтун", mass_kg=150, balloon_volume_m3=800,
                         max_speed_kmh=40)
print(samovar.get_status())

print("летим 20 км:", samovar.move(20, "air"), "ч")
print("стену перелетим?", samovar.can_overcome("wall"))
print("под мостом пройдем?", samovar.can_overcome("low_bridge"))

print("идем пешком 4 км:", samovar.move(4, "ground"), "ч")
print("под мостом пройдем?", samovar.can_overcome("low_bridge"))

samovar.brew_tea(4)
print("пар после четырех чашек:", samovar.steam)

for distance, terrain in ((15, "air"), (1, "water")):
    try:
        samovar.move(distance, terrain)
    except SamovarError as error:
        print(type(error).__name__, "-", error)

samovar.add_coal(50)
print("летим 15 км:", samovar.move(15, "air"), "ч")

samovar.tear_balloon()
print("после вороны:", samovar.get_status())
print("реку пересечем?", samovar.can_overcome("river"))

samovar.patch_balloon()
samovar.add_coal(1000)
print("после ремонта и угля:", samovar.get_status())
```

Вывод:

```
{'name': 'Пыхтун', 'steam': 100.0, 'position_km': 0.0, 'is_flying': False, 'balloon_intact': True, 'can_fly': True}
летим 20 км: 0.5 ч
стену перелетим? True
под мостом пройдем? False
идем пешком 4 км: 0.4 ч
под мостом пройдем? True
пар после четырех чашек: 28.0
SamovarOutOfSteam - not enough steam: required 30.0, have 28.0
SamovarCannotSwim - samovar cannot swim: water puts out the fire
летим 15 км: 0.375 ч
после вороны: {'name': 'Пыхтун', 'steam': 48.0, 'position_km': 39.0, 'is_flying': False, 'balloon_intact': False, 'can_fly': False}
реку пересечем? False
после ремонта и угля: {'name': 'Пыхтун', 'steam': 100.0, 'position_km': 39.0, 'is_flying': False, 'balloon_intact': True, 'can_fly': True}
```

## 3. Что проговорить по ходу

1. **Подъемная сила.** Оболочка 800 м³ поднимает `800 × 0.25 = 200` кг. Наш аппарат весит 150 кг, поэтому `can_fly == True`.
2. **Препятствия разные.** Стена зависит от того, в воздухе ли аппарат (`is_flying`), низкий мост - от того, на земле ли он, а река - от способности лететь (`can_fly`).
3. **Атомарность.** На 15 км полета нужно 30 пара, а есть 28. Выбрасывается `SamovarOutOfSteam` с `required` и `available`, а состояние не меняется.
4. **Вода.** `move(..., "water")` всегда дает `SamovarCannotSwim`. По порядку из SPEC 6.3 эта проверка идет раньше проверки пара.
5. **Ворона.** `tear_balloon()` - аварийная посадка: пар и позиция сохраняются, лететь нельзя.
6. **Ремонт и уголь.** `patch_balloon()` не поднимает аппарат с земли, а `add_coal(1000)` упирается в потолок 100.

## 4. Если спросят про спорные места

Вопросы к ТЗ и тестам собраны в [BUGREPORT.md](BUGREPORT.md). Там же записано, как каждый из них сделан в коде сейчас.
