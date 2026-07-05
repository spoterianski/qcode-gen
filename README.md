# qcode-gen

Генератор QR-кодов для печати в фотоальбоме.

## Установка

```bash
uv sync
```

## Использование

### Из файла со списком URL

```bash
uv run python main.py -i urls.txt
```

### Один или несколько URL

```bash
uv run python main.py -u "https://example.com/page/1" -u "https://example.com/page/2"
```

### Размер для печати

По умолчанию — **2.5×2.5 см @ 300 DPI** (295×295 px) — под фотоальбом:

```bash
uv run python main.py -i urls.txt --size-cm 2.5 --dpi 300
```

Другой размер:

```bash
uv run python main.py -i urls.txt --size-cm 3 --dpi 300
```

### Формат urls.txt

```
# комментарии начинаются с #
https://example.com/page/1
page-01|https://example.com/album/1
page-2 https://example.com/page/2
https://example.com/page/3
```

### Параметры

| Параметр | По умолчанию | Описание |
|----------|--------------|----------|
| `--size-cm` | 2.5 | Размер QR-кода в см |
| `--dpi` | 300 | Разрешение для печати |
| `-o`, `--output-dir` | output | Папка для PNG |
| `-i`, `--input` | — | Файл со списком URL |
| `-u`, `--url` | — | URL (можно несколько раз) |
| `--error-level` | H | Коррекция ошибок (L/M/Q/H) |
| `--border` | 4 | Тихая зона в модулях QR |
