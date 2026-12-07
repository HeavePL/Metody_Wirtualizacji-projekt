import re
from models import WorkLog

def validate(log: WorkLog):
    log.first_name = capitalize_name(log.first_name)
    log.last_name = capitalize_name(log.last_name)
    log.date = log.date.strip()
    log.start_hour = log.start_hour.strip()
    log.end_hour = log.end_hour.strip()
    if len(log.first_name) > 100:
        raise ValueError("Imię nie może być dłuższe niż 100 znaków.")
    if len(log.last_name) > 100:
        raise ValueError("Nazwisko nie może być dłuższe niż 100 znaków.")
    pattern_hour = r"([01]\d|2[0-3]):[0-5]\d"
    pattern_date = r"\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])"
    pattern_name = r"[A-ZĄĆĘŁŃÓŚŹŻa-ząćęłńóśźż]+(?:[- ][A-ZĄĆĘŁŃÓŚŹŻa-ząćęłńóśźż]+)*"
    if not re.fullmatch(pattern_hour, log.start_hour) or not re.fullmatch(pattern_hour, log.end_hour):
        raise ValueError("Niepoprawny format godziny. Poprawny format: HH:MM")
    if not re.fullmatch(pattern_date, log.date):
        raise ValueError("Niepoprawny format daty. Poprawny format: YYYY-MM-DD")
    if not re.fullmatch(pattern_name, log.first_name):
        raise ValueError("Niepoprawny format imienia. Dozwolone są tylko litery, spacje i myślniki.")
    if not re.fullmatch(pattern_name, log.last_name):
        raise ValueError("Niepoprawny format nazwiska. Dozwolone są tylko litery, spacje i myślniki.")
    if log.total_minutes() < 0:
        raise ValueError("Godzina zakończenia nie może być wcześniejsza niż godzina rozpoczęcia.")
    return log

def capitalize_name(name: str):
    name = name.strip()
    name = re.sub(r"\s*-\s*", "-", name)
    name = re.sub(r"\s+", " ", name)
    temp_name = ""
    idx = 0
    for i in range(len(name)):
        if name[i] == " " or name[i] == "-":
            temp_name += name[idx:i].capitalize() + name[i]
            idx = i + 1
    temp_name += name[idx:].capitalize()
    return temp_name