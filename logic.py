# Модуль с логикой подсчета и проверки времени

class TimeInputError(Exception):
    """Ошибка при вводе некорректного времени"""
    pass


def format_stopwatch(elapsed):
    # Переводим секунды в формат ЧЧ:ММ:СС.МС
    if elapsed < 0:
        elapsed = 0.0

    total_ms = round(elapsed * 100)
    hours = total_ms // 360000
    minutes = (total_ms % 360000) // 6000
    seconds = (total_ms % 6000) // 100
    ms = total_ms % 100

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{ms:02d}"


def format_timer(total_sec):
    # Форматируем секунды таймера в ЧЧ:ММ:СС
    if total_sec < 0:
        total_sec = 0

    hours = total_sec // 3600
    minutes = (total_sec % 3600) // 60
    seconds = total_sec % 60

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def check_and_parse_time(h_str, m_str, s_str):
    # Если поле оставили пустым, считаем за 0
    h_str = h_str.strip() or "0"
    m_str = m_str.strip() or "0"
    s_str = s_str.strip() or "0"

    try:
        h = int(h_str)
        m = int(m_str)
        s = int(s_str)
    except ValueError:
        raise TimeInputError("Вводить можно только целые числа!")

    if h < 0 or m < 0 or s < 0:
        raise TimeInputError("Время не может быть меньше нуля.")

    if m >= 60 or s >= 60:
        raise TimeInputError("Минуты и секунды должны быть от 0 до 59.")

    total = h * 3600 + m * 60 + s
    if total == 0:
        raise TimeInputError("Задайте время больше 0 секунд.")

    return total
