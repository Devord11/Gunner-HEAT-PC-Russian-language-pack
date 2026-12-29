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

    # 4) простые регулярные правила для динамических строк HUD
    regex_rules = [
        (r"^Ammo: (.+)$", "БК: $1"),
        (r"^Distance: (.+)$", "Дистанция: $1"),
        (r"^Time: (.+)$", "Время: $1"),
        (r"^Shooter: (.+)$", "Стрелок: $1"),
        (r"^Next: (.+)$", "Далее: $1"),
        (r"^HDG: (.+)$", "КУРС: $1"),
    ]
    for pat, rep in regex_rules:
        lines.append(f"r:{escape(pat)}={escape(rep)}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Готово: {OUT} — {len(lines)} строк (UI: {len(ui)}, реплики: {len(voice)})")


if __name__ == "__main__":
    main()
