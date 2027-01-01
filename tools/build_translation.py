#!/usr/bin/env python3
"""Собирает translation/main.txt для XUnity.AutoTranslator из TSV-словарей.

Формат TSV: <English>\t<Русский> (без экранирования).
Скрипт:
  - применяет шаблонные правила для реплик экипажа (числа, позывные, команды);
  - читает явные пары из translation/*.tsv;
  - экранирует '=' и переводы строк;
  - пишет BepInEx-совместимый main.txt.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TR = ROOT / "translation"
OUT = TR / "main.txt"

COLORS = {
    "Black": "Чёрный", "black": "Чёрный",
    "Blue": "Синий", "blue": "Синий",
    "Green": "Зелёный", "green": "Зелёный",
    "Red": "Красный", "red": "Красный",
    "White": "Белый", "white": "Белый",
}
NUMS = {
    "One": "Один", "Two": "Два", "Three": "Три", "Four": "Четыре",
    "Five": "Пять", "Six": "Шесть", "Seven": "Семь", "Eight": "Восемь",
    "Nine": "Девять", "Ten": "Десять", "Zero": "Ноль",
    "one": "один", "two": "два", "three": "три", "four": "четыре",
    "five": "пять", "six": "шесть", "seven": "семь", "eight": "восемь",
    "nine": "девять", "ten": "десять", "zero": "ноль",
}
HUNDRED = {
    "One": "Сто", "Two": "Двести", "Three": "Триста", "Four": "Четыреста",
    "Five": "Пятьсот", "Six": "Шестьсот", "Seven": "Семьсот", "Eight": "Восемьсот",
    "Nine": "Девятьсот", "Ten": "Тысяча",
    "one": "сто", "two": "двести", "three": "триста", "four": "четыреста",
    "five": "пятьсот", "six": "шестьсот", "seven": "семьсот", "eight": "восемьсот",
    "nine": "девятьсот", "ten": "тысяча",
}
THOUSAND = {
    "One": "Тысяча", "Two": "Две тысячи", "Three": "Три тысячи", "Four": "Четыре тысячи",
    "Five": "Пять тысяч", "Six": "Шесть тысяч", "Seven": "Семь тысяч",
    "Eight": "Восемь тысяч", "Nine": "Девять тысяч", "Ten": "Десять тысяч",
    "one": "тысяча", "two": "две тысячи", "three": "три тысячи", "four": "четыре тысячи",
    "five": "пять тысяч", "six": "шесть тысяч", "seven": "семь тысяч",
    "eight": "восемь тысяч", "nine": "девять тысяч", "ten": "десять тысяч",
}
CLOCK = {
    "One": "Час", "Two": "Два часа", "Three": "Три часа", "Four": "Четыре часа",
    "Five": "Пять часов", "Six": "Шесть часов", "Seven": "Семь часов",
    "Eight": "Восемь часов", "Nine": "Девять часов", "Ten": "Десять часов",
    "Eleven": "Одиннадцать часов", "Twelve": "Двенадцать часов",
}
AMMO = {
    "HE": "ОФ", "HEAT": "КС", "HEP": "БФ", "sabot": "БПС",
    "battlesight": "боевой прицел", "beehive": "шрапнель", "can": "картечь",
    "cannister": "картечь", "coax": "спаренный", "missile": "ракета",
}
TARGET = {
    "PC": "БТР", "AT": "ПТ", "RPG": "РПГ", "RPG team": "расчёт РПГ",
    "anti-tank": "ПТ", "chopper": "вертолёт", "tank": "танк",
    "troops": "пехота", "truck": "грузовик",
}


TITLE = "Gunner, HEAT, PC!"


def voice_patterns(s: str):
    """Шаблонные переводы реплик экипажа. Возвращает перевод или None."""
    # Название игры в главном меню должно остаться английским:
    # эта же строка есть среди реплик экипажа («Наводчик, КС, БТР!»), поэтому
    # не переводим её вовсе.
    if s == TITLE:
        return None
    m = re.fullmatch(r"(This is )?(Black|Blue|Green|Red|White|black|blue|green|red|white) ([1-6])([.!]?)", s)
    if m:
        color = COLORS[m.group(2)]
        n = m.group(3)
        if m.group(1):
            return f"Это {color} {n}{m.group(4)}"
        return f"{color} {n}{m.group(4)}" if m.group(4) == "!" else s
    m = re.fullmatch(r"Gunner, (HE|HEAT|HEP|sabot|battlesight|beehive|can|cannister|coax|missile), "
                     r"(PC|AT|RPG|RPG team|anti-tank|chopper|tank|troops|truck)([.!])", s)
    if m:
        return f"Наводчик, {AMMO[m.group(1)]}, {TARGET[m.group(2)]}{m.group(3)}"
    m = re.fullmatch(r"Squad, missile, (PC|anti-tank|chopper|tank|troops|truck)([.!])", s)
    if m:
        return f"Отделение, ракета, {TARGET[m.group(1)]}{m.group(2)}"
    m = re.fullmatch(r"Fire,? (fire )?(HE|HEAT|sabot|HEP)!", s)
    if m:
        if m.group(1):
            return f"Огонь, огонь {AMMO[m.group(2)]}!"
        return f"Огонь {AMMO[m.group(2)]}!"
    m = re.fullmatch(r"Battle ?carry (HE|HEAT|sabot)([.!])", s)
    if m:
        return f"Боевой заряд {AMMO[m.group(1)]}{m.group(2)}"
    m = re.fullmatch(r"(One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Zero|"
                     r"one|two|three|four|five|six|seven|eight|nine|ten|zero) (hundred|thousand)", s)
    if m:
        word, unit = m.group(1), m.group(2)
        return (HUNDRED if unit == "hundred" else THOUSAND)[word]
    m = re.fullmatch(r"(One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Zero|"
                     r"one|two|three|four|five|six|seven|eight|nine|ten|zero)-Zero", s)
    if m:
        return f"{NUMS[m.group(1)]}-Ноль"
    m = re.fullmatch(r"(One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Zero|"
                     r"one|two|three|four|five|six|seven|eight|nine|ten|zero)[.!]?", s)
    if m:
        return NUMS[m.group(1)]
    m = re.fullmatch(r"(One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve) o'clock( ahead)?!", s)
    if m:
        base = CLOCK[m.group(1)]
        return base + (" впереди!" if m.group(2) else "!")
    m = re.fullmatch(r"at (\d+)", s)
    if m:
        return f"на {m.group(1)}"
    m = re.fullmatch(r"(Left|Right) ?-?(\d+)!", s)
    if m:
        side = "Влево" if m.group(1) == "Left" else "Вправо"
        return f"{side}-{m.group(2)}!"
    if s == "Left, left, left, left, left!":
        return "Влево, влево, влево, влево, влево!"
    if s == "Right, right, right! Traverse right!":
        return "Вправо, вправо, вправо! Поворот вправо!"
    return None


def escape(s: str) -> str:
    # XUnity: '=' экранируется как '\=', CR и LF — как '\r' и '\n'.
    # CR сохраняем отдельно: HUD-шаблоны игры используют CRLF, и ключ должен совпасть точь-в-точь.
    return (s.replace("\\", "\\\\").replace("=", "\\=")
             .replace("\r", "\\r").replace("\n", "\\n"))


def load_tsv(path: Path):
    pairs = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if "\t" not in raw:
            raise SystemExit(f"Нет табуляции в строке: {raw!r} ({path.name})")
        en, ru = raw.split("\t", 1)
        # в TSV переносы строк и CR записываются как \n и \r
        en = en.replace("\\r", "\r").replace("\\n", "\n")
        ru = ru.replace("\\r", "\r").replace("\\n", "\n")
        pairs.append((en, ru))
    return pairs


LINE_SPLIT_RE = re.compile(r"\r\n|\n")


def derive_line_translations(pairs):
    """Собирает построчные переводы из многострочных блоков.

    Игра сама склеивает динамические блоки (HUD, разбор выстрела, отчёт о
    повреждениях) из строк, поэтому таких комбинаций в main.txt бесконечно
    много. XUnity-сплиттер режет неизвестный блок на строки, а здесь мы
    получаем словарь для перевода каждой строки по отдельности.
    """
    counts = {}
    for en, ru in pairs:
        if "\n" not in en and "\r" not in en:
            continue
        en_lines = LINE_SPLIT_RE.split(en)
        ru_lines = LINE_SPLIT_RE.split(ru)
        if len(en_lines) != len(ru_lines):
            continue
        for a, b in zip(en_lines, ru_lines):
            if not a or not b:
                continue
            variants = counts.setdefault(a, {})
            variants[b] = variants.get(b, 0) + 1

    result = {}
    for en, variants in counts.items():
        result[en] = max(variants.items(), key=lambda kv: kv[1])[0]

    # Отдельные названия боеприпасов и техники для строк вида
    # «3BM32 APFSDS-T (0 + 13)», «Ammo: ...», «Next: ...».
    extra = {}
    for en, ru in list(result.items()) + list(pairs):
        for prefix_en, prefix_ru in (("Ammo: ", "Боеприпас: "), ("Next: ", "Далее: ")):
            if en.startswith(prefix_en) and ru.startswith(prefix_ru):
                src = en[len(prefix_en):]
                dst = ru[len(prefix_ru):]
                if src and dst:
                    extra.setdefault(src, dst)
        m_en = re.fullmatch(r"(.+?) \((\d+) \+ (\d+)\)", en)
        m_ru = re.fullmatch(r"(.+?) \((\d+) \+ (\d+)\)", ru)
        if m_en and m_ru:
            extra.setdefault(m_en.group(1), m_ru.group(1))
    for en, ru in extra.items():
        result.setdefault(en, ru)
    return result


def main():
    explicit = {}
    for f in sorted(TR.glob("*_ru*.tsv")):
        if f.name == "ui_ru.tsv":
            continue
        for en, ru in load_tsv(f):
            explicit.setdefault(en, ru)

    # 1) явные пары реплик экипажа + шаблонные
    voice = dict(explicit)
    src = TR / "voice_source.txt"
    if src.exists():
        missing = []
        for s in src.read_text(encoding="utf-8").splitlines():
            if not s:
                continue
            if s in voice:
                continue
            ru = voice_patterns(s)
            if ru:
                voice[s] = ru
            else:
                missing.append(s)
        if missing:
            print("НЕ ПЕРЕВЕДЕНЫ реплики экипажа:")
            for m in missing:
                print("  ", repr(m))

    # 2) строки интерфейса
    ui = {}
    ui_path = TR / "ui_ru.tsv"
    if ui_path.exists():
        for en, ru in load_tsv(ui_path):
            ui[en] = ru

    # 2b) построчные переводы для динамических многострочных блоков
    derived = derive_line_translations(list(voice.items()) + list(ui.items()))

    # 3) защита: русский текст не должен переводить сам себя
    lines = []
    seen = set()
    for en, ru in [(k, v) for k, v in ui.items()] + [(k, v) for k, v in voice.items()]:
        # Тождественные пары (имена в титрах, обозначения НАТО, титул игры) тоже пишем:
        # так они защищены от повторного перевода онлайн-переводчиком.
        if not en or not ru or en in seen:
            continue
        seen.add(en)
        lines.append(f"{escape(en)}={escape(ru)}")

    # 3b) защищённые строки: игра разбирает их как значения enum/логики
    # (например, ParseFactionByToggle -> Enum.Parse(toggle.text)), поэтому
    # переводить их нельзя. Пишем тождественный перевод, чтобы онлайн-переводчик
    # не отправлял их в Google.
    protect_path = TR / "protect.txt"
    if protect_path.exists():
        for raw in protect_path.read_text(encoding="utf-8").splitlines():
            key = raw.strip()
            if not key or key in seen:
                continue
            seen.add(key)
            lines.append(f"{escape(key)}={escape(key)}")

    # 3c) построчные переводы: только для строк, которых ещё нет в явных словарях
    for en, ru in derived.items():
        if not en or not ru or en in seen:
            continue
        seen.add(en)
        lines.append(f"{escape(en)}={escape(ru)}")

    # 4) регулярные правила для динамических строк HUD и разбора выстрела.
    # Важно: список просматривается с конца, поэтому специфичные правила
    # должны идти позже общих.
    regex_rules = [
        (r"^Distance: (.+)$", "Дистанция: $1"),
        (r"^Distance: ([\d\s\u00a0.,]+)m$", "Дистанция: $1 м"),
        (r"^Time: (.+)$", "Время: $1"),
        (r"^Time: (\d+)h:(\d+)m:(\d+)s:(\d+)ms$", "Время: $1ч:$2м:$3с:$4мс"),
        (r"^HDG: (.+)$", "КУРС: $1"),
        (r"^Shot (\d+) of (\d+):$", "Выстрел $1 из $2:"),
        (r"^([\d\s\u00a0.,]+) meters$", "$1 метров"),
        (r"^([\d\s\u00a0.,]+)m$", "$1 м"),
        (r"^([\d\s\u00a0.,]+)km$", "$1 км"),
        (r"^(-?[\d.,]+) km/h - Gear (-?\d+)$", "$1 км/ч — передача $2"),
        (r"^Completed in (\d+)h:(\d+)m:(\d+)s$", "Завершено за $1ч:$2м:$3с"),
        (r"^Engine damaged \((\d+)%\)$", "Двигатель повреждён ($1%)"),
        (r"^Transmission damaged \((\d+)%\)$", "Трансмиссия повреждена ($1%)"),
        (r"^(\d+)kmh$", "$1 км/ч"),
    ]
    for pat, rep in regex_rules:
        lines.append(f"r:{escape(pat)}={escape(rep)}")

    # 5) сплиттеры: режут многострочный блок на строки (с сохранением
    # переводов строк) и разбирают строки с динамическими значениями.
    # Благодаря этому Google не получает склеенные блоки и не вставляет
    # лишние пустые строки, а каждая строка переводится по словарю.
    splitter_rules = [
        (r"^(?<line>[^\r\n]*)(?<sep_i>\r\n|\n|\r)(?<rest>[\s\S]*)$", "${line}${sep_i}${rest}"),
        (r"^(?<name>.+?) \((?<ready_i>\d+) \+ (?<reserve_i>\d+)\)$", "${name} (${ready_i} + ${reserve_i})"),
        (r"^(?<name>.+?) \(PLAYER\)$", "${name} (ИГРОК)"),
        (r"^Shooter: (?<name>.+)$", "Стрелок: ${name}"),
        (r"^Target: (?<name>.+)$", "Цель: ${name}"),
        (r"^Ammo: (?<name>.+)$", "Боеприпас: ${name}"),
        (r"^Next: (?<name>.+)$", "Далее: ${name}"),
        (r"^Moving (?<ammo>.+?) from wet rack storage to ammo carousel \((?<sec_i>\d+) seconds?\)$", "Перенос ${ammo} из мокрой укладки в карусель боеукладки (${sec_i} сек.)"),
        (r"^\[Finishing\] Moving (?<ammo>.+?) from wet rack storage to ammo carousel \((?<sec_i>\d+) seconds?\)$", "[Завершение] Перенос ${ammo} из мокрой укладки в карусель боеукладки (${sec_i} сек.)"),
        (r"^Moving (?<ammo>.+?) from left hull rack to ready rack \((?<sec_i>\d+) seconds?\)$", "Перенос ${ammo} из левой укладки корпуса в готовую укладку (${sec_i} сек.)"),
        (r"^Moving (?<ammo>.+?) from hull front rack to turret ready rack \((?<sec_i>\d+) seconds?\)$", "Перенос ${ammo} из передней укладки корпуса в готовую укладку башни (${sec_i} сек.)"),
        (r"^Moving (?<ammo>.+?) from rear hull rack to hull wet storage \((?<sec_i>\d+) seconds?\)$", "Перенос ${ammo} из задней укладки корпуса в мокрую укладку корпуса (${sec_i} сек.)"),
    ]
    for pat, rep in splitter_rules:
        lines.append(f"sr:{escape(pat)}={escape(rep)}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Готово: {OUT} — {len(lines)} строк (UI: {len(ui)}, реплики: {len(voice)})")


if __name__ == "__main__":
    main()
