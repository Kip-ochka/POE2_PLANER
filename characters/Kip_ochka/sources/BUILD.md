# Фликер мечник 1.0

Целевой билд для Kip_ochka. Дуэлянт, Мастер оружия (Duelist1). Автор экспорта — Qordes.
[Планер Maxroll](https://maxroll.gg/poe2/planner/mj78gt02)

Источник данных — локальный экспорт «Фликер мечник 1.0 - Фликер мечник 1.0.build» из папки BuildPlanner игры.

## Навигация

- [Дерево — когда выбирать общие очки, I, II или III](#when-sets)
- [Внутриигровой планер Kip_ochka с подсказками на узлах](../work/Kip_ochka%20-%20Perforate%20to%20Flicker.build)
- [Уровни 1–43 без сброса дерева — Перфорация → Потрошение](../work/Kip_ochka%20-%20Perforate%201-43.md)
- [Как работает Фликер — выжимка из ролика Qordes](FLICKER.md)
- [Ступени прокачки и ограничения экспорта](#progression)
- [Умения и поддержки](#skills)
- [Экипировка и свойства](#gear)
- Пассивы: [общие 1–25](#passives-1), [26–50](#passives-26), [51–75](#passives-51), [76–100](#passives-76)
- Пассивы комплектов: [1](#weapon-set-1), [2](#weapon-set-2), [3](#weapon-set-3)

Из корня проекта найди границы разделов командой `rg -n '^## ' characters/Kip_ochka/sources/BUILD.md` и открой только нужный диапазон строк.

<a id="progression"></a>
## Прокачка

- У всех записей диапазон уровней 0–100. Порядок вложения пассивов задан номерами шагов. Разбивки по актам, уровней перехода на связки и распределения умений по комплектам в экспорте нет.
- Общих шагов 100, записей 101: у шага 98 две записи в порядке экспорта. Для комплектов 1/2/3 — отдельные последовательности из 28/27/28 записей.
- По оружию: две Khanda в комплекте 1, две Greentusk в комплекте 2, Redblade Banner в левой руке комплекта 3.
- Название пресета содержит «Фликер», отдельной записи с ID SkillGemFlickerStrike в списке умений нет.

<a id="skills"></a>
## Умения и поддержки

Таблица сохраняет порядок экспорта. В ней приведены короткие внутренние имена из ID: убраны путь и префиксы SkillGem/SupportGem. Суффиксы Two/Three оставлены как в файле.

| Умение | Поддержки |
| --- | --- |
| AscendancyBloodOfTheArena | Precision |
| ShieldBlock | — |
| Eviscerate | Momentum, CloseCombatTwo, Heft, SilasHunger, AtaluiBloodletting |
| Berserk | UhtredsExodus |
| WhispersOfTheDamned | Reprieve, RagingCry, EchoingCry, Tireless, MagnifiedEffectTwo |
| ScavengedPlating | PersistenceTwo, PhysicalMastery, UhtredsAugury |
| Sandblast | ErodingSands, ArmourExplosion, MagnifiedEffectTwo, UruksSmelting, ZerphisLegacy |
| HeraldOfBlood | MagnifiedEffectTwo, ExecuteTwo, OverpowerTwo, LifeThiefThree |
| Engage | MartialTempoTwo, RageThree, ProfusionTwo, AncestralAdvantage, AncestralCallTwo |
| WarBanner | MagnifiedEffectTwo, PersistenceTwo, DaressosPassion, Mobility |
| RendingDash | MartialTempoTwo, DismemberTwo, IngenuityTwo |

<a id="gear"></a>
## Экипировка

Слоты и позиции взяты из экспорта. Свойства идут в порядке автора, «#» обозначает значение без указанного числа.

| Слот | Предмет или база | Свойства по приоритету автора |
| --- | --- | --- |
| Weapon1 | Khanda (Str/Dex Base) | 1. #% increased Physical Damage (local)<br>2. Adds # to # Physical Damage (local)<br>3. # to Accuracy Rating (local)<br>4. #% increased Attack Speed (local)<br>5. # to Level of all Attack Skills<br>6. Leeches #% of Physical Damage as Life (local) |
| Offhand1 | Khanda (Str/Dex Base) | 1. #% increased Physical Damage (local)<br>2. Adds # to # Physical Damage (local)<br>3. Adds # to # Cold Damage (local)<br>4. #% increased Attribute Requirements (local)<br>5. # to Level of all Attack Skills<br>6. Leeches #% of Physical Damage as Mana (local) |
| Weapon2 | Greentusk | 1. Adds (8-12) to (14-20) Physical Damage (local)<br>2. (10-15)% increased Attack Speed (local)<br>3. +(10-20) to Dexterity<br>4. Engage applies Parried on Hit while in Off-hand / Hits do not remove the Parried Debuff while in your Main Hand / All Hits count as Consuming the Parried Debuff while in your Main Hand (local) |
| Offhand2 | Greentusk | Как в Weapon2 |
| Offhand3 | Redblade Banner | 1. (16-37)% increased Block chance (local)<br>2. (62-146)% increased Armour (local)<br>3. +(16-37) to Strength<br>4. +(78-183) to Stun Threshold<br>5. Enemies in your Presence have double Power<br>6. Gain Redblade Ferocity for (6-10) seconds when your Warcry counts at least (16-24) Power |
| Helm1 | Warmonger Greathelm (Str Base) | 1. # to Armour (local)<br>2. #% increased Armour (local)<br>3. # to maximum Life<br>4. #% to Fire Resistance<br>5. #% to Lightning Resistance<br>6. #% of Armour also applies to Elemental Damage |
| BodyArmour1 | Warlord Cuirass (Str Base) | 1. # to Armour (local)<br>2. #% increased Armour (local)<br>3. # to maximum Life<br>4. #% to Cold Resistance<br>5. #% of Armour also applies to Elemental Damage<br>6. # Life Regeneration per second |
| Gloves1 | Vaal Mitts (Str Base) | 1. Adds # to # Physical Damage to Attacks<br>2. # to maximum Life<br>3. # to maximum Mana<br>4. # to Level of all Melee Skills<br>5. # to Dexterity<br>6. #% of Armour also applies to Elemental Damage |
| Boots1 | Ornate Greaves (Str Base) | 1. #% increased Movement Speed<br>2. # to Armour (local)<br>3. #% increased Armour (local)<br>4. #% to Cold Resistance<br>5. #% of Armour also applies to Elemental Damage<br>6. Immune to Chill |
| Amulet1 | Gold Amulet | 1. #% increased Armour<br>2. #% increased maximum Energy Shield<br>3. # to Level of all Melee Skills<br>4. # to Intelligence<br>5. #% to Fire Resistance<br>6. #% increased Global Armour, Evasion and Energy Shield<br>7. Allocates # |
| Ring1 | Topaz Ring | 1. #% increased Explicit Resistance Modifier magnitudes (local)<br>2. Adds # to # Physical Damage to Attacks<br>3. # to Accuracy Rating<br>4. #% to Fire Resistance<br>5. #% to Cold Resistance<br>6. Leech #% of Physical Attack Damage as Mana |
| Ring2 | Ruby Ring | 1. Adds # to # Physical Damage to Attacks<br>2. Adds # to # Lightning damage to Attacks<br>3. # to maximum Life<br>4. #% to all Elemental Resistances<br>5. #% to Lightning Resistance<br>6. #% to Lightning and Chaos Resistances |
| Belt1 | Ryslatha's Coil | 1. +(80-100) to maximum Life<br>2. (30-50)% increased Flask Life Recovery rate<br>3. (30-40)% more maximum Physical Attack Damage<br>4. 30% less minimum Physical Attack Damage |
| Flask1 [0] | Ultimate Life Flask | 1. #% increased Amount Recovered (local)<br>2. #% increased maximum Charges (local) |
| Flask1 [1] | Cradle of Blood | 1. No Mana Recovery (local)<br>2. Gains (2-5) Charges when you use a skill per 1% of maximum Life in that Skill's Upfront Cost (local)<br>3. (200-400)% increased maximum Charges (local)<br>4. Requires no charge to use (local)<br>5. Consumes all charges when used to grant Bloodwell for (8-12) seconds (local) |
| Trinket1 [2] | Forsaken Bangle | 1. (12-31)% increased Duration (local)<br>2. (39-61)% of Chaos damage you prevent when Hit Recouped as Life and Mana during effect (local) |
| Trinket1 [3] | For Utopia | 1. Defend with 200% of Armour during effect (local) |
| Trinket1 [4] | Rite of Passage | 1. Possessed by Spirit Of The Wolf for (8-24) seconds on use (local) |

<a id="when-sets"></a>
## Когда выбирать общий узел или набор оружия

**Пока играешь одним мечом с парированием, бери шаги 1–30 в общем режиме.** Даже если в руках оружие I, выбирать I для каждого узла не нужно. Если раньше собрал два «Зелёных бивня» и перенёс Наступление на II, уже можно вернуться за скоростью атаки у старта.

В [планере Kip_ochka](../work/Kip_ochka%20-%20Perforate%20to%20Flicker.build) наведи курсор на узел и смотри **первую строку**. Номер шага отсчитывается отдельно для общего пути и каждого набора. Общий шаг 41 и 41-й уровень героя могут наступить в разное время.

| Что написано на узле | Что выбрать в дереве | Когда брать |
| --- | --- | --- |
| **ОБЩИЙ** | Отключи выбор набора вверху справа | По порядку 1–92. Узел останется активным при смене оружия. Силу или ловкость выбирай по тексту подсказки. |
| **ТОЛЬКО I** · красный | Набор I | С двуручным мечом после общего 30 возьми I · 1–2 до Singular Purpose. С одноручным отложи эти два узла. |
| **ТОЛЬКО II** · зелёный | Набор II | Когда Наступление назначено на II с двумя «Зелёными бивнями». Возвращайся к общему 1 за II · 1–3. Пока парируешь и бьёшь на I, пропусти II. |
| **ТОЛЬКО III** · синий | Набор III | После Manifold Master, когда «Шёпот проклятых» назначен на III. От общего 41 доступна отдельная ветка III · 19–27. Начало по нумерации, III · 1, отходит от общего 72. |
| **ВОСХОЖДЕНИЕ** | Очки восхождения | Первые два сразу вложи в малый узел и Manifold Master. В экспорте это строки 99–100. Ждать 100-го уровня не нужно. |

**Пример на развилке у двуручного меча.** Общие 28, 29 и 30 дают урон двуручного оружия. Следующий узел с таким же бонусом уже относится к I. Нажми стрелку у I, возьми I · 1 и I · 2 (Singular Purpose), отключи выбор набора. Вернись к общему 18 и возьми броню на общем шаге 31. Если двуручника или очков набора пока нет, иди от 30 сразу к 31 и вернись за I позже.

**Как считать очки.** Одно свободное очко можно вложить в один общий узел или распределить по-разному в доступных наборах в пределах лимита специализации. Например, за одно очко можно взять I · 1 для двуручника и II · 1 для Наступления. При смене оружия будет работать только соответствующий узел. Если стрелка недоступна, проверь свободные очки, лимит набора и связь с уже взятым узлом. Не трать общее очко на цветную ветку ради подсветки.

**Мастерства выбирай сразу после Manifold Master.** Он открывает III, переводит шесть обычных очков в очки наборов и даёт по одному бесплатному мастерству на набор. Выбери I — Conviction, II — Determination, III — Ruin. В таблицах это последние строки, но проходить ради них всю ветку не требуется.

### От каких общих шагов идут ветки

Число слева от стрелки — уже взятый **общий** шаг. Справа — номера узлов **только выбранного набора**. Это места соединения веток. Возвращайся к ним, когда используешь соответствующее умение и хватает очков. После каждой ветки верни общий режим и продолжай с первого пропущенного общего шага.

| Набор | Общий шаг → шаги набора |
| --- | --- |
| [I · основная атака](#weapon-set-1) | **30 → 1–2** · **17 → 3–6** · **41 → 7–9** · **72 → 10–17** · **12 → 18–23** · **10 → 24–27** |
| [II · Наступление](#weapon-set-2) | **1 → 1–3** · **20 → 4–7** · **55 → 8–12** · **40 → 13–17** · **39 → 18–20** · **11 → 21–23** · **10 → 24–26** |
| [III · клич](#weapon-set-3) | **72 → 1–4** · **74 → 5–18** · **41 → 19–27** |

Связи сверены с [деревом PoE 2 версии 1.0 в Path of Building](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/blob/dev/src/TreeData/1_0/tree.json). Порядок подключения наборов — рекомендация для Kip_ochka. Подробнее про [распределение очков](https://mobalytics.gg/poe-2/guides/dual-specialisation), [Manifold Master](https://poe2db.tw/us/Master_at_Arms) и [привязку умений к оружию](FLICKER.md).

<a id="passives"></a>
## Как читать пассивы

Шаг → ID узла для вложения → название *следующего* узла из подсказки автора → рекомендуемый вариант, если указан. Цвета вариантов сохранены в HEX из экспорта. У последнего шага каждой ветки подсказки о следующем узле нет.

<a id="passives-1"></a>
## Общие пассивы 1–25

| Шаг | ID узла | Следующий узел | Рекомендуемый вариант |
| --- | --- | --- | --- |
| 1 | projectiles18 | Projectile Damage |  |
| 2 | projectiles19 | Projectile Damage |  |
| 3 | projectiles20 | Projectile Damage |  |
| 4 | projectiles21_ | Remorseless |  |
| 5 | duelist_mercenary_notable2 | Projectile Damage |  |
| 6 | projectiles7 | Projectile Damage |  |
| 7 | projectiles6__ | Ricochet |  |
| 8 | projectiles28_ | Projectile Damage |  |
| 9 | projectiles4__ | Attribute (Attribute [#86BDA3]) |  |
| 10 | dexterity30_ | Attribute (Attribute [#86BDA3]) | Attribute [#86BDA3] |
| 11 | strength37 | Attribute (Attribute [#86BDA3]) | Attribute [#86BDA3] |
| 12 | strength36 | Attribute (Attribute [#86BDA3]) | Attribute [#86BDA3] |
| 13 | strength38 | Attribute (Attribute [#C8676E]) | Attribute [#86BDA3] |
| 14 | strength39_ | Attribute (Attribute [#86BDA3]) | Attribute [#C8676E] |
| 15 | strength40_ | Attribute (Attribute [#86BDA3]) | Attribute [#86BDA3] |
| 16 | strength41 | Attribute (Attribute [#C8676E]) | Attribute [#86BDA3] |
| 17 | strength42 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 18 | strength22 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 19 | strength21 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 20 | strength19 | Melee Damage | Attribute [#C8676E] |
| 21 | melee19 | Melee Damage |  |
| 22 | melee56 | Smash |  |
| 23 | melee55 | Melee Damage |  |
| 24 | melee54 | Brutal |  |
| 25 | marauder_brute_notable1 | Armour |  |

<a id="passives-26"></a>
## Общие пассивы 26–50

| Шаг | ID узла | Следующий узел | Рекомендуемый вариант |
| --- | --- | --- | --- |
| 26 | armour5 | Sturdy Metal |  |
| 27 | armour35 | Two Handed Damage |  |
| 28 | two_handed1 | Two Handed Damage |  |
| 29 | two_handed2 | Two Handed Damage |  |
| 30 | two_handed3 | Armour |  |
| 31 | armour19 | Armour |  |
| 32 | armour8 | Armour |  |
| 33 | armour11 | Polished Iron |  |
| 34 | armour12 | Armour |  |
| 35 | armour20 | Armour |  |
| 36 | armour22 | Blade Catcher |  |
| 37 | armour32 | Rage on Hit |  |
| 38 | rage8 | Attribute (Attribute [#C8676E]) |  |
| 39 | strength50 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 40 | strength79 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 41 | strength76 | Attribute (Attribute [#86BDA3]) | Attribute [#C8676E] |
| 42 | attributes18 | Attribute (Attribute [#C8676E]) | Attribute [#86BDA3] |
| 43 | attributes17_ | Attribute (Attribute [#86BDA3]) | Attribute [#C8676E] |
| 44 | attributes85 | Attribute (Attribute [#C8676E]) | Attribute [#86BDA3] |
| 45 | strength85 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 46 | strength84 | Attribute (Attribute [#86BDA3]) | Attribute [#C8676E] |
| 47 | attributes7 | Sword Damage | Attribute [#86BDA3] |
| 48 | sword1 | Sword Speed |  |
| 49 | sword7_ | Sword Speed |  |
| 50 | sword8 | Sword Damage |  |

<a id="passives-51"></a>
## Общие пассивы 51–75

| Шаг | ID узла | Следующий узел | Рекомендуемый вариант |
| --- | --- | --- | --- |
| 51 | sword11_ | [Jewel] Socket |  |
| 52 | jewel_slot1974 | Ripping Blade |  |
| 53 | sword14 | Attribute (Attribute [#86BDA3]) |  |
| 54 | strength83 | Attribute (Attribute [#C8676E]) | Attribute [#86BDA3] |
| 55 | strength81 | All Attributes | Attribute [#C8676E] |
| 56 | attributes107 | Strength |  |
| 57 | attributes103 | Strength |  |
| 58 | attributes101 | Gem Enthusiast |  |
| 59 | attributes100_ | All Attributes |  |
| 60 | attributes108 | Strength |  |
| 61 | attributes109 | Strength |  |
| 62 | attributes112 | Crystallised Immunities |  |
| 63 | attributes115 | Attribute (Attribute [#C8676E]) |  |
| 64 | dexterity79 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 65 | strength82 | Reduced Slows on You | Attribute [#C8676E] |
| 66 | cooldowns18 | Reduced Slows on You |  |
| 67 | cooldowns19 | Momentum |  |
| 68 | cooldowns13 | Life Leech |  |
| 69 | life_leech25 | Life Leech and Life |  |
| 70 | life_leech28_ | Goring |  |
| 71 | life_leech16 | Attribute (Attribute [#C8676E]) |  |
| 72 | strength71 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 73 | attributes6 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 74 | strength70 | Giant's Blood | Attribute [#C8676E] |
| 75 | passive_keystone_giants_blood | Armour |  |

<a id="passives-76"></a>
## Общие пассивы 76–100

| Шаг | ID узла | Следующий узел | Рекомендуемый вариант |
| --- | --- | --- | --- |
| 76 | armour47 | Armour |  |
| 77 | armour46 | Armour |  |
| 78 | armour48 | Tempered Defences |  |
| 79 | armour49 | Maximum Rage |  |
| 80 | rage3 | Maximum Rage |  |
| 81 | rage2 | Maximum Rage |  |
| 82 | rage1 | Battle Trance |  |
| 83 | rage6 | Armour Break and Physical Damage |  |
| 84 | armour_break28 | Physical Damage |  |
| 85 | armour_break29 | Cruel Methods |  |
| 86 | armour_break37 | [Jewel] Socket |  |
| 87 | jewel_slot1986 | Dual Wielding Speed |  |
| 88 | dual_wielding7 | Dual Wielding Speed |  |
| 89 | dual_wielding6_ | Dual Wielding Damage |  |
| 90 | dual_wielding5 | Dual Wielding Speed |  |
| 91 | dual_wielding9 | Blade Flurry |  |
| 92 | dual_wielding8 | Armour and Evasion |  |
| 93 | AscendancyDuelist1Style1Choice1Small2 | Formative Years (Pit Fighter [#8888FF]) |  |
| 94 | AscendancyDuelist1StyleSelection1 | Armour and Evasion | Pit Fighter [#8888FF] |
| 95 | AscendancyDuelist1Style1Choice2Small2 | Defensive Styles (Life Leech can Overflow maximum Life / 80% less amount of Life Leeched while on Full Life [#8888FF]) |  |
| 96 | AscendancyDuelist1Style3Choice2Notable3 | Attack Damage | Life Leech can Overflow maximum Life / 80% less amount of Life Leeched while on Full Life [#8888FF] |
| 97 | AscendancyDuelist1Style1Choice2Small1 | Traditions of Combat |  |
| 98 | AscendancyDuelist1StyleSelection3 | Vaal Artefacts |  |
| 98 | AscendancyDuelist1Style3Choice1Notable1 | Passive Points |  |
| 99 | AscendancyDuelist1Style1Choice1Small3 | Manifold Master |  |
| 100 | AscendancyDuelist1ThreeWeaponSetsNode_ | — |  |

<a id="weapon-set-1"></a>
## Пассивы комплекта 1

**Только I.** [Первая развилка](#when-sets) после общего шага 30. Узлы 1–2 нужны с двуручником. За площадью атак на шагах 3–6 возвращайся к общему 17.

| Шаг | ID узла | Следующий узел | Рекомендуемый вариант |
| --- | --- | --- | --- |
| 1 | two_handed4 | Singular Purpose |  |
| 2 | two_handed8 | Attack Area Damage and Area |  |
| 3 | area_attacks20 | Attack Area Damage and Area |  |
| 4 | area_attacks21 | Attack Area Damage and Area |  |
| 5 | area_attacks22 | Devastation |  |
| 6 | area_attacks28 | Frenzy Charge Duration |  |
| 7 | accuracy14 | Frenzy Charge Duration |  |
| 8 | accuracy6 | Combat Prowess |  |
| 9 | accuracy17 | Boosted Skill Damage |  |
| 10 | boosted_skills4 | Boosted Skill Intimidate Chance |  |
| 11 | boosted_skills5 | Boosted Skill Intimidate Chance |  |
| 12 | boosted_skills6__ | For Justice |  |
| 13 | boosted_skills2 | Boosted Skill Area of Effect |  |
| 14 | boosted_skills14 | Boosted Skill Area of Effect |  |
| 15 | boosted_skills15 | For Battle |  |
| 16 | boosted_skills3 | Boosted Skill Damage |  |
| 17 | boosted_skills9 | Two Handed Damage |  |
| 18 | two_handed7 | Two Handed Damage |  |
| 19 | two_handed5_ | Two Handed Damage |  |
| 20 | two_handed6 | Two Handed Damage |  |
| 21 | two_handed20 | Two Handed Damage |  |
| 22 | two_handed17 | Overwhelm |  |
| 23 | two_handed18 | Attribute (Attribute [#C8676E]) |  |
| 24 | dexterity69 | Melee Damage | Attribute [#C8676E] |
| 25 | melee23_ | Melee Damage |  |
| 26 | melee24_ | Heavy Weaponry |  |
| 27 | melee37_ | Weapon Mastery: Conviction |  |
| 28 | AscendancyDuelist1Style3Choice3Notable3 | — |  |

<a id="weapon-set-2"></a>
## Пассивы комплекта 2

**Только II.** Когда перенесёшь Наступление на II, начни от общего шага 1. Для шагов 4–7 вернись к общему 20. [Все ответвления](#when-sets).

| Шаг | ID узла | Следующий узел | Рекомендуемый вариант |
| --- | --- | --- | --- |
| 1 | attack_speed2_ | Attack Speed |  |
| 2 | attack_speed1 | Attack Speed |  |
| 3 | attack_speed14 | Attribute (Attribute [#C8676E]) |  |
| 4 | strength58 | Skill Speed | Attribute [#C8676E] |
| 5 | attack_speed53 | Skill Speed |  |
| 6 | attack_speed54 | Blood Rush |  |
| 7 | attack_speed55 | Attribute (Attribute [#C8676E]) |  |
| 8 | dexterity77 | Attack Speed | Attribute [#C8676E] |
| 9 | attack_speed42 | Attack Speed |  |
| 10 | attack_speed45 | Attack Speed |  |
| 11 | attack_speed43 | Sand in the Eyes |  |
| 12 | attack_speed35 | Attack Speed |  |
| 13 | attack_speed28 | Attack Speed |  |
| 14 | attack_speed13_ | Attack Speed |  |
| 15 | attack_speed4 | Attack Speed |  |
| 16 | attack_speed29 | Mass Hysteria |  |
| 17 | attack_speed33 | Life Leech |  |
| 18 | life_leech5_ | Life Leech |  |
| 19 | life_leech3 | Voracious |  |
| 20 | life_leech14 | Parry Debuff Duration |  |
| 21 | duelist84 | Full Counter |  |
| 22 | duelist50 | Parry Debuff Duration |  |
| 23 | duelist81 | Cooldown Recovery Rate |  |
| 24 | cooldowns2 | Volatile Catalyst |  |
| 25 | cooldowns20 | Cooldown Recovery Rate |  |
| 26 | cooldowns1 | Weapon Mastery: Determination |  |
| 27 | AscendancyDuelist1Style3Choice2Notable2 | — |  |

<a id="weapon-set-3"></a>
## Пассивы комплекта 3

**Только III.** После Manifold Master и назначения клича на III начни от общего 72 или возьми отдельную ветку 19–27 от общего 41. Для шагов 5–18 нужен общий 74. [Все ответвления](#when-sets).

| Шаг | ID узла | Следующий узел | Рекомендуемый вариант |
| --- | --- | --- | --- |
| 1 | warcries29 | Warcry Speed |  |
| 2 | warcries35 | Warcry Speed |  |
| 3 | warcries37 | Urgent Call |  |
| 4 | warcries34 | Attribute (Attribute [#C8676E]) |  |
| 5 | strength69 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 6 | attributes71 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 7 | strength67 | Empowered Attack Damage | Attribute [#C8676E] |
| 8 | warcries9 | Empowered Attack Damage |  |
| 9 | warcries7_ | Empowered Attack Damage |  |
| 10 | warcries8 | Vocal Empowerment |  |
| 11 | warcries12 | Attribute (Attribute [#C8676E]) |  |
| 12 | strength65_ | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 13 | strength64 | Empowered Attack Damage and Power Counted | Attribute [#C8676E] |
| 14 | warcries38 | Empowered Attack Damage |  |
| 15 | warcries48 | Inherited Strength |  |
| 16 | warcries49 | Empowered Attack Damage and Power Counted |  |
| 17 | warcries36 | Roaring Cries |  |
| 18 | warcries39 | Attribute (Attribute [#C8676E]) |  |
| 19 | attributes59_ | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 20 | strength75 | Attribute (Attribute [#C8676E]) | Attribute [#C8676E] |
| 21 | attributes82 | Warcry Cooldown | Attribute [#C8676E] |
| 22 | warcries5 | Empowered Attack Damage |  |
| 23 | warcries6 | Bravado |  |
| 24 | warcries16 | Warcry Cooldown |  |
| 25 | warcries52 | Warcry Speed |  |
| 26 | warcries30 | Escalation |  |
| 27 | warcries53 | Weapon Mastery: Ruin |  |
| 28 | AscendancyDuelist1Style1Choice1Notable2 | — |  |
