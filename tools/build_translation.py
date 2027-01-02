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


# --- Нормализация оружейных, патронных и целевых строк в готовых переводах ---
EQUIP_RULES = [
    (r"^Coaxial gun (.+)$", r"Спаренный пулемёт \1"),
    (r"^\.50 caliber machine gun (.+)$", r"12,7-мм пулемёт \1"),
    (r"^12\.7mm [Mm]achine [Gg]un (.+)$", r"12,7-мм пулемёт \1"),
    (r"^7\.62mm [Mm]achine [Gg]un (.+)$", r"7,62-мм пулемёт \1"),
    (r"^14\.5mm machine gun (.+)$", r"14,5-мм пулемёт \1"),
    (r"^(\d+)mm Gun (.+)$", r"\1-мм пушка \2"),
    (r"^(\d+)mm gun (.+)$", r"\1-мм пушка \2"),
    (r"^(\d+)mm cannon (.+)$", r"\1-мм пушка \2"),
    (r"^(\d+)mm machine gun (.+)$", r"\1-мм пулемёт \2"),
    (r"^(\d+)mm AP Round$", r"\1-мм бронебойный снаряд"),
    (r"^(\d+)mm HEAT Round$", r"\1-мм кумулятивный снаряд"),
    (r"^(\d+)mm HE shell$", r"\1-мм осколочно-фугасный снаряд"),
    (r"^7\.62x51mm ball \((.+)\)$", r"7,62×51-мм патрон (\1)"),
    (r"^7\.62x51mm ball$", r"7,62×51-мм патрон"),
    (r"^7\.62x51mm Ball (.+)$", r"7,62×51-мм патрон \1"),
    (r"^7\.62x51mm Tracer (.+)$", r"7,62×51-мм трассирующий \1"),
    (r"^7\.62x54mm Ball$", r"7,62-мм патрон"),
    (r"^7\.62x54mm Tracer$", r"7,62-мм трассирующий"),
    (r"^12\.7mm tracer$", r"12,7-мм трассирующий"),
    (r"^M2HB belt \((.+)\)$", r"лента M2HB (\1)"),
    (r"^M2HB belt$", r"лента M2HB"),
    (r"^12\.7mm \((.+)\)$", r"12,7-мм (\1)"),
    (r"^Launcher (.+)$", r"Пусковая установка \1"),
    (r"^(.+) launcher$", r"Пусковая установка \1"),
    (r"^Hold to fire: (.+)s$", r"Удерживать для стрельбы: \1 с"),
    (r"^(?:Удерживать огонь|Удержание огня|Удерживать для стрельбы|Удержание для стрельбы): (.+)$",
     r"Удерживать для стрельбы: \1"),
    (r"^Time Scale: \((.+)\)$", r"Масштаб времени: (\1)"),
]

TARGET_CODE_LETTERS = str.maketrans({"Л": "L", "л": "L", "М": "M", "м": "M", "Н": "H", "н": "H"})


def localize_line(line: str) -> str:
    if not line:
        return line
    for pref in ("Боеприпас: ", "Далее: "):
        if line.startswith(pref):
            return pref + localize_line(line[len(pref):])
    for pat, rep in EQUIP_RULES:
        new = re.sub(pat, rep, line)
        if new != line:
            line = new
            break
    m = re.fullmatch(r"(?:Цель|Мишень)\s+([A-Za-zА-Яа-я]{1,3}-\d+)", line)
    if m:
        return "Цель " + m.group(1).translate(TARGET_CODE_LETTERS)
    m = re.fullmatch(r"([A-Za-zА-Яа-я]{1,3}-\d+)\s+(?:Цель|Мишень)", line)
    if m:
        return "Цель " + m.group(1).translate(TARGET_CODE_LETTERS)
    m = re.fullmatch(r"Пробитая\s+(?:цель|мишень)\s+([A-Za-zА-Яа-я]{1,3}-\d+)", line)
    if m:
        return "Пробитая цель " + m.group(1).translate(TARGET_CODE_LETTERS)
    return line


def localize_text(text: str) -> str:
    parts = re.split(r"(\r\n|\n|\r)", text)
    return "".join(p if p in ("\r\n", "\n", "\r") else localize_line(p) for p in parts)


# --- Динамические переносы боеприпасов между укладками ---
RACK_FROM = {
    "semi-ready rack": "второй очереди",
    "ready rack": "готовой укладки",
    "left hull rack": "левой укладки корпуса",
    "right hull rack": "правой укладки корпуса",
    "rear hull rack": "задней укладки корпуса",
    "hull spare rack": "запасной укладки корпуса",
    "floor spare rack": "напольной запасной укладки",
    "floor upright rack": "напольной вертикальной укладки",
    "hull front rack": "передней укладки корпуса",
    "turret ready rack": "готовой укладки башни",
    "turret spares": "укладки ЗИП башни",
    "hull wet storage": "мокрой укладки корпуса",
    "wet rack storage": "мокрой укладки",
    "ammo carousel": "карусели боеукладки",
}
RACK_TO = {
    "semi-ready rack": "вторую очередь",
    "ready rack": "готовую укладку",
    "left hull rack": "левую укладку корпуса",
    "right hull rack": "правую укладку корпуса",
    "rear hull rack": "заднюю укладку корпуса",
    "hull spare rack": "запасную укладку корпуса",
    "floor spare rack": "напольную запасную укладку",
    "floor upright rack": "напольную вертикальную укладку",
    "hull front rack": "переднюю укладку корпуса",
    "turret ready rack": "готовую укладку башни",
    "turret spares": "укладку ЗИП башни",
    "hull wet storage": "мокрую укладку корпуса",
    "wet rack storage": "мокрую укладку",
    "ammo carousel": "карусель боеукладки",
}
RACK_PAIRS = [
    ("semi-ready rack", "ready rack"),
    ("left hull rack", "ready rack"),
    ("right hull rack", "ready rack"),
    ("left hull rack", "right hull rack"),
    ("rear hull rack", "left hull rack"),
    ("rear hull rack", "right hull rack"),
    ("rear hull rack", "hull wet storage"),
    ("left hull rack", "hull wet storage"),
    ("right hull rack", "hull wet storage"),
    ("hull front rack", "turret ready rack"),
    ("wet rack storage", "ammo carousel"),
    ("hull spare rack", "ready rack"),
    ("floor spare rack", "ready rack"),
    ("floor upright rack", "ready rack"),
    ("right hull rack", "floor upright rack"),
    ("turret spares", "rear hull rack"),
    ("turret spares", "hull wet storage"),
]
RACK_PAIR_PHRASES = {
    ("semi-ready rack", "ready rack"): ("второй очереди", "первую"),
}


def moving_splitter_rules():
    rules = []
    for src, dst in RACK_PAIRS:
        frm, to = RACK_PAIR_PHRASES.get((src, dst), (RACK_FROM[src], RACK_TO[dst]))
        base = rf"Moving (?<ammo>.+?) from {src} to {dst} \((?<sec_i>\d+) seconds?\)"
        rules.append((f"^{base}$", f"Перенос ${{ammo}} из {frm} в {to} (${{sec_i}} сек.)"))
        rules.append((f"^\\[Finishing\\] {base}$", f"[Завершение] Перенос ${{ammo}} из {frm} в {to} (${{sec_i}} сек.)"))
        rules.append((f"^\\[Canceling\\] {base}$", f"[Отмена] Перенос ${{ammo}} из {frm} в {to} (${{sec_i}} сек.)"))
    return rules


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
        ru = localize_text(ru.replace("\\r", "\r").replace("\\n", "\n"))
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
        # Орудия, пулемёты, калибры и патронные строки HUD (для будущих комбинаций)
        (r"^Coaxial gun (.+)$", "Спаренный пулемёт $1"),
        (r"^\.50 caliber machine gun (.+)$", "12,7-мм пулемёт $1"),
        (r"^(\d+)mm Gun (.+)$", "$1-мм пушка $2"),
        (r"^(\d+)mm gun (.+)$", "$1-мм пушка $2"),
        (r"^(\d+)mm cannon (.+)$", "$1-мм пушка $2"),
        (r"^(\d+)mm machine gun (.+)$", "$1-мм пулемёт $2"),
        (r"^7\.62mm [Mm]achine [Gg]un (.+)$", "7,62-мм пулемёт $1"),
        (r"^12\.7mm [Mm]achine [Gg]un (.+)$", "12,7-мм пулемёт $1"),
        (r"^(\d+)mm AP Round$", "$1-мм бронебойный снаряд"),
        (r"^(\d+)mm HEAT Round$", "$1-мм кумулятивный снаряд"),
        (r"^(\d+)mm HE shell$", "$1-мм осколочно-фугасный снаряд"),
        (r"^7\.62x51mm ball \((.+)\)$", "7,62×51-мм патрон ($1)"),
        (r"^7\.62x51mm ball$", "7,62×51-мм патрон"),
        (r"^7\.62x51mm Ball (.+)$", "7,62×51-мм патрон $1"),
        (r"^7\.62x51mm Tracer (.+)$", "7,62×51-мм трассирующий $1"),
        (r"^M2HB belt \((.+)\)$", "лента M2HB ($1)"),
        (r"^M2HB belt$", "лента M2HB"),
        (r"^12\.7mm \((.+)\)$", "12,7-мм ($1)"),
        (r"^Launcher (.+)$", "Пусковая установка $1"),
        (r"^(.+) launcher$", "Пусковая установка $1"),
        (r"^9P135M launcher$", "Пусковая установка 9П135М"),
        (r"^Launcher 9P56M$", "Пусковая установка 9П56М"),
        (r"^9K113$", "9К113"),
        (r"^Time Scale: \((.+)\)$", "Масштаб времени: ($1)"),
        (r"^Hold to fire: (.+)s$", "Удерживать для стрельбы: $1 с"),
        (r"^([A-Z]{1,3}-\d+) Target$", "Цель $1"),
        (r"^Penetrated ([A-Z]{1,3}-\d+) Target$", "Пробитая цель $1"),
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
        *moving_splitter_rules(),
    ]
    for pat, rep in splitter_rules:
        lines.append(f"sr:{escape(pat)}={escape(rep)}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Готово: {OUT} — {len(lines)} строк (UI: {len(ui)}, реплики: {len(voice)})")


if __name__ == "__main__":
    main()
