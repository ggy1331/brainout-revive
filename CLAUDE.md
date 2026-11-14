# BRAIN / OUT Classic

Версия GGY. Ветка **`classic`** репозитория https://github.com/ggy1331/brainout-revive, отходит от `master` —
чистого оригинала desertkun (MIT, © 2022 desertkun, файл `LICENSE` не трогаем). Вторая версия игры —
**Redux** (markozph) — живёт в ветке `revive`, её общий контекст — `CLAUDE.md` в той ветке.

## Правила работы

- Общаемся по-русски, коротко и без лишнего жаргона.
- Не пушим в репозиторий desertkun (remote `upstream`), только в `origin`.
- `.bat` / `.ps1` — только CRLF (закреплено в `.gitattributes`).
- Перед установкой системных программ — спросить.
- Находки и решения — в «Журнал» в конце файла.
- Коммиты по идее markozph или с его участием — трейлер
  `Co-authored-by: markozph <349534636+markozph@users.noreply.github.com>`.
- Соавтора везде (коммиты, релизы, README, журнал) подписываем только как `markozph`, без имени — его просьба.

## Релизы Classic

- Тег **`classic-vX.Y.Z`**, архив **`BrainOut-Classic-vX.Y.Z-Windows.zip`**, заголовок «Classic vX.Y.Z».
- **Никогда не помечать последним:** `gh release create classic-vX.Y.Z ... -R ggy1331/brainout-revive --target classic --latest=false`.
  Обновитель Redux у всех игроков берёт `releases/latest` и понимает только теги `vX.Y.Z`.

## Что такое Classic

Оригинальная игра, урезанная до минимума:
- режим deathmatch, карты Госпиталь и Торговый центр (`bin/server/maps-set-classic.json`);
- оружие: АКМС (`sl-pri-akm`), АК-74, M4A1, MP5, СВД (ПСО — часть модели, снять нельзя), ТОЗ-34, Макаров, нож;
  граната `sl-grn-he`; перки бронежилет (`sl-pl-heavy`) и шлем; формы зелёная и синяя;
- нет: прогрессии (опыт, уровни, открытия, контракты, навыки), валют и колб, износа и клинов,
  миникарты, бега, прицеливания (кроме СВД), скинов оружия, обвесов, достижений, пропуска, кейсов;
- из revive перенесены только ники (`--name`, профили `server/profiles/<ник>.json`) и окно без рамки на 1 px выше экрана.

## Сборка

Нужны JDK 17 и Python 3.10 с окружением из основной папки (`../brainout/build/pyenv`, пакеты
`pycryptodome cffi pillow` + форк `hjson-py` desertkun).

1. Если из `data/packages/base` удалялись файлы — сначала удалить `data/tmp/client/base` и `data/tmp/server/base`
   (`make_data` не убирает старые файлы из своей копии и не перепаковывает атлас, если картинки не новее его).
2. Из `scripts`: `make_data.py client` и `make_data.py server`.
3. `python classic/classic_package.py bin/client/packages/base.zip bin/server/packages/base.zip`.
4. `JAVA_HOME=C:\Program Files\Java\jdk-17`, `gradlew.bat clean server:dist desktop:dist`.
5. Папка игры: `python classic/make_classic_folder.py --jre <папка jre>` → `../BrainOut-classic-game`
   (не `../BrainOut-classic`: в Windows это та же папка, что и репозиторий).

Чистка данных (уже сделана, повторять при возврате контента): `classic/prune_content.py` — описания, до
которых не дойти по ссылкам; `classic/prune_assets.py` — модели, картинки и звуки без ссылок. Оба с `--delete`.

## Запуск

- `host.bat [боты]` — сервер и сам хост; `connect.bat [IP]` — друг по IP (Radmin/LAN). Ник спрашивается
  один раз и хранится в `name.txt`.
- Логи: `server-last.log`, `client-last.log` рядом с ярлыками.

## Планы (обсуждено 2026-11-14)

- Режим закладки бомбы на основе «Штурма» (`ServerAssaultRealization`: раунды без возрождения уже есть),
  deathmatch — разминка, пока собираются игроки. Точки закладки — в настройках карты на сервере.
- Видимость: все игроки всегда видны, без меток и ников над головами; камера закреплена на самом близком приближении.
- Сеть без Radmin по образцу E4MC: ретранслятор на старом ноутбуке GGY (белый динамический IP → DuckDNS,
  проброс портов на роутере), туннель рядом с сервером хоста, друзья подключаются по коду. Потом — подбор по рейтингу.

## Журнал

- 2026-11-14 — Ветка `classic` от `master`: урезанный набор (`classic_package.py`), ярлыки, ники и окно без рамки
  из revive; вырезаны прогрессия, валюты, износ, миникарта, бег; удалено ~9 тыс. файлов контента и ресурсов;
  прицеливание только у СВД с несъёмным ПСО. `base.zip` клиента 14,5 МБ, папка игры 243 МБ.
- Грабли: оригинальный клиент по умолчанию в эксклюзивном полноэкранном режиме — снимки окна (PrintWindow)
  отдают старый кадр; для тестов `bin/client/settings.json` с `fullscreen:false`. Мышь через PostMessage игра
  не принимает (захватывает курсор).
