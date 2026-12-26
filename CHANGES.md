# История изменений

## 26.12.2026 — Направленный удар и анимации голема

[`fb4f652`](https://github.com/alfestary-tech/ArcProject/commit/fb4f652ca28101a42048a65a51630683ad58ad0d)

Ударная волна идёт от передней грани голема до края платформы в сторону его взгляда. За спиной голема и в прыжке герой избегает урона. Добавлены 80 кадров для покоя, ходьбы, двух атак и смерти. В обеих атаках проверка попадания совпадает с 11-м кадром.

Основные файлы — `python/stone_golem.py`, `assets/stone_golem/`, `settings/enemy_settings.json`, `README.md`, `CHANGES.md`.

## 26.12.2026 — Каменный голем

[`49b00e5`](https://github.com/alfestary-tech/ArcProject/commit/49b00e53d75f46b83dea7fd0fe22ee7d7246b67d)

Добавлены патруль, удар кулаком и удар по земле. На платформах 6 и 19 появились големы. Интерфейс показывает имя и здоровье ближайшего противника.

Основные файлы — `python/stone_golem.py`, `python/enemy.py`, `python/level.py`, `python/main.py`, `settings/`, `assets/stone_golem/`.

## 26.12.2026 — Экран настроек

[`f2fe0f9`](https://github.com/alfestary-tech/ArcProject/commit/f2fe0f9cd0169564719d848b5349cc1cb409d547)

Добавлены масштабируемая панель, переключатель полного экрана, подсказки управления и кнопка возврата.

Основные файлы — `python/main.py`.

## 26.12.2026 — Главное меню

[`c2bb393`](https://github.com/alfestary-tech/ArcProject/commit/c2bb393e88de995ea7d613788356c4c2ced7d78f)

Подключены фон и три состояния кнопок. Клавиша M открывает меню с сохранением текущего уровня. Время нагрева кнопок задаётся в JSON.

Основные файлы — `python/main.py`, `settings/settings.json`, `assets/buttons/`, `assets/maps/background.png`.

## 22.12.2026 — Загрузка настроек из JSON

[`9643a27`](https://github.com/alfestary-tech/ArcProject/commit/9643a27a38ab217a08fb84061633fd890bf6c567)

Модули игры получают параметры из трёх файлов через settings.py. Пути вынесены в dir_path.py, файл настроек игрока переименован в player_settings.json.

Основные файлы — `python/settings.py`, `python/dir_path.py`, `settings/`.

## 22.12.2026 — Параметры персонажей и уровня

[`4fd5f71`](https://github.com/alfestary-tech/ArcProject/commit/4fd5f7142bbf294a6626c16ea40f7d1d87d5a797)

Заполнены JSON-файлы игрока и противника. Общие параметры игры и уровня объединены в settings.json.

Основные файлы — `settings/`.

## 19.12.2026 — Структура настроек

[`4f41956`](https://github.com/alfestary-tech/ArcProject/commit/4f41956fa145ed7f1eff63515014da0575740fb4)

Создана папка settings с пятью JSON-файлами для последующего переноса параметров.

Основные файлы — `settings/`, `GIT_WORKFLOW.md`.

## 19.12.2026 — Спрайтовые атаки

[`fd8a44a`](https://github.com/alfestary-tech/ArcProject/commit/fd8a44a35a0f3fd5d576b48d63047d6817335364)

Добавлены кадры ударов героя и рыцаря. Удалён модуль attack_animation.py, обновлены отрисовка персонажей и комментарии к методам.

Основные файлы — `python/player.py`, `python/enemy.py`, `assets/`.

## 19.12.2026 — Клинок и удар сверху

[`be5cf1d`](https://github.com/alfestary-tech/ArcProject/commit/be5cf1d422e3fd1da0d7d511ffc7e8f3e4c2615c)

Добавлены атака по ЛКМ, отскок при приземлении на врага и перезарядки. Мир расширен до 2480 × 1440, обновлена расстановка рыцарей и осколков.

Основные файлы — `python/player.py`, `python/level.py`, `python/main.py`, `python/settings.py`.

## 19.12.2026 — Рыцарь и его атаки

[`929151b`](https://github.com/alfestary-tech/ArcProject/commit/929151ba3b19b5dc7ac09f6d85d2578cfa992dbc)

Рыцарь патрулирует платформу, преследует героя и бьёт после подготовки. Добавлены индикаторы здоровья и отображение зоны удара.

Основные файлы — `python/enemy.py`, `python/level.py`, `python/main.py`, `assets/ruin_knight/`.

## 18.12.2026 — Камера и полный экран

[`bb0dbb5`](https://github.com/alfestary-tech/ArcProject/commit/bb0dbb5a39ad5fd793a71ecc4717ab3e343a8695)

Камера следует за героем и учитывает границы мира. Добавлена подстройка обзора под размер окна.

Основные файлы — `python/main.py`, `python/level.py`, `python/settings.py`.

## 18.12.2026 — Описание Ruin Knight

[`dd7f026`](https://github.com/alfestary-tech/ArcProject/commit/dd7f0261cfec556884b1ff1c770eed45b5a0c55e)

В README описаны демонстрационный класс рыцаря, загрузка кадров для двух направлений и патрулирование.

Основные файлы — `README.md`.

## 17.12.2026 — Документация проекта

[`64e8ac6`](https://github.com/alfestary-tech/ArcProject/commit/64e8ac6c37c3ea85f7044926093ea7624cdf6a60)

Обновлены описание структуры игры и журнал работ. В README разобраны сбор осколков и условие открытия портала.

Основные файлы — `README.md`, `CHANGES.md`.

## 17.12.2026 — Анимации Пепла и прохождение уровня

[`7d1a504`](https://github.com/alfestary-tech/ArcProject/commit/7d1a504cd4a5227aea98c5186f651e4976380e2c)

Подключены спрайты движения и прыжков, обновлены хитбоксы и платформы. Добавлены сбор осколков и завершение уровня у портала.

Основные файлы — `python/player.py`, `python/hitbox.py`, `python/level.py`, `python/main.py`, `assets/`.

## 16.12.2026 — Движение и столкновения

[`169ec01`](https://github.com/alfestary-tech/ArcProject/commit/169ec01f733140919852cbc547755e67be9a1962)

Код перенесён в python/. Реализованы движение, прыжок, создание платформ через Builder и проверка столкновений через HitBox.

Основные файлы — `python/player.py`, `python/builder.py`, `python/hitbox.py`, `python/level.py`, `python/main.py`.

## 16.12.2026 — Структура проекта

[`f8618ed`](https://github.com/alfestary-tech/ArcProject/commit/f8618ed7817e045aec9653cdff0e6b442fd7c7f0)

Созданы исходные модули игры, правила игнорирования файлов и инструкция по совместной работе с Git.

Основные файлы — `main.py`, `player.py`, `enemy.py`, `level.py`, `boss.py`, `settings.py`, `.gitignore`, `GIT_WORKFLOW.md`.
