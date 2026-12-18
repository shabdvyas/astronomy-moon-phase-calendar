"""Astronomy moon-phase calendar.

Computes the Moon's phase for any date from a known new moon
(6 January 2000) and the 29.53059-day synodic month, then builds a
monthly calendar marking new, quarter and full moons.
"""
import calendar
import math
from dataclasses import dataclass
from datetime import date, timedelta

SYNODIC_MONTH = 29.53059
KNOWN_NEW_MOON = date(2000, 1, 6)

PHASES = [
    (0.00, "New Moon", "🌑"), (0.125, "Waxing Crescent", "🌒"),
    (0.25, "First Quarter", "🌓"), (0.375, "Waxing Gibbous", "🌔"),
    (0.50, "Full Moon", "🌕"), (0.625, "Waning Gibbous", "🌖"),
    (0.75, "Last Quarter", "🌗"), (0.875, "Waning Crescent", "🌘"),
]


@dataclass
class MoonInfo:
    day: date
    age_days: float
    phase_name: str
    emoji: str
    illumination_percent: float


def moon_age(day):
    elapsed = (day - KNOWN_NEW_MOON).days
    return elapsed % SYNODIC_MONTH


def moon_info(day):
    age = moon_age(day)
    fraction = age / SYNODIC_MONTH
    # Nearest of the eight named phases.
    index = int((fraction * 8) + 0.5) % 8
    _, name, emoji = PHASES[index]
    illumination = (1 - math.cos(2 * math.pi * fraction)) / 2 * 100
    return MoonInfo(day, round(age, 1), name, emoji, round(illumination, 1))


def next_phase(day, target_fraction):
    """Next date on which the moon reaches target_fraction (0=new)."""
    age = moon_age(day)
    target_age = target_fraction * SYNODIC_MONTH
    wait = (target_age - age) % SYNODIC_MONTH
    return day + timedelta(days=math.ceil(wait))


def month_calendar(year, month):
    lines = [f"Moon calendar - {calendar.month_name[month]} {year}"]
    for week in calendar.monthcalendar(year, month):
        cells = []
        for day_number in week:
            if day_number == 0:
                cells.append("      ")
            else:
                info = moon_info(date(year, month, day_number))
                cells.append(f"{day_number:2d}{info.emoji} ")
        lines.append(" ".join(cells))
    return "\n".join(lines)


def key_dates(year, month):
    first = date(year, month, 1)
    events = []
    for label, fraction in [("New Moon", 0.0), ("First Quarter", 0.25),
                            ("Full Moon", 0.5), ("Last Quarter", 0.75)]:
        when = next_phase(first, fraction)
        if when.month == month:
            events.append((when, label))
    return sorted(events)


def best_stargazing_nights(year, month, count=5):
    """Darkest nights of the month: lowest illumination."""
    days = [date(year, month, d)
            for d in range(1, calendar.monthrange(year, month)[1] + 1)]
    ranked = sorted(days, key=lambda d: moon_info(d).illumination_percent)
    return [(d, moon_info(d).illumination_percent) for d in ranked[:count]]


if __name__ == "__main__":
    today = date(2026, 12, 18)
    info = moon_info(today)
    print(f"{today}: {info.emoji} {info.phase_name}, age {info.age_days} "
          f"days, {info.illumination_percent}% illuminated")
    print(month_calendar(2026, 12))
    print("Key dates:", key_dates(2026, 12))
    print("Best stargazing:", best_stargazing_nights(2026, 12))
