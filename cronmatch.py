"""Cron expression matching with Vixie day rules."""

from datetime import datetime

MONTH_NAMES = {
    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
    'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
}

DOW_NAMES = {
    'sun': 0, 'mon': 1, 'tue': 2, 'wed': 3, 'thu': 4, 'fri': 5, 'sat': 6
}

FIELD_RANGES = [
    (0, 59),   # minute
    (0, 23),   # hour
    (1, 31),   # day of month
    (1, 12),   # month
    (0, 6),    # day of week (0=Sunday)
]


def _parse_field(field, index):
    """Parse a single cron field and return a set of matching values."""
    min_val, max_val = FIELD_RANGES[index]
    values = set()

    # Handle day-of-week name aliases and 7=Sunday
    if index == 4:
        max_val = 7  # Allow 7 as Sunday

    for part in field.split(','):
        part = part.strip()
        if not part:
            raise ValueError(f"Empty part in field {index}: {field}")

        # Handle step
        step = 1
        if '/' in part:
            base, step_str = part.split('/', 1)
            try:
                step = int(step_str)
            except ValueError:
                raise ValueError(f"Invalid step: {step_str}")
            if step == 0:
                raise ValueError(f"Step cannot be 0: {part}")
        else:
            base = part

        # Handle range
        if '-' in base:
            range_parts = base.split('-', 1)
            try:
                start = _parse_value(range_parts[0], index)
                end = _parse_value(range_parts[1], index)
            except ValueError as e:
                raise ValueError(f"Invalid range in field {index}: {e}")
            if start > end:
                raise ValueError(f"Reversed range in field {index}: {base}")
            for v in range(start, end + 1, step):
                if v <= max_val:
                    values.add(v)
        elif base == '*':
            for v in range(min_val, max_val + 1, step):
                values.add(v)
        else:
            try:
                val = _parse_value(base, index)
            except ValueError as e:
                raise ValueError(f"Invalid value in field {index}: {e}")
            if val < min_val or val > max_val:
                raise ValueError(f"Value {val} out of range [{min_val},{max_val}] in field {index}")
            values.add(val)

    return values


def _parse_value(token, index):
    """Parse a single value token, handling names for month and day-of-week."""
    token = token.strip()
    if index == 3:  # month
        if token.lower() in MONTH_NAMES:
            return MONTH_NAMES[token.lower()]
    elif index == 4:  # day of week
        if token.lower() in DOW_NAMES:
            return DOW_NAMES[token.lower()]
    try:
        return int(token)
    except ValueError:
        raise ValueError(f"Invalid token: {token}")


def cron_match(expr, dt):
    """
    Check if a datetime matches a cron expression.

    Args:
        expr: 5-field cron expression (minute hour day-of-month month day-of-week)
        dt: datetime.datetime to check

    Returns:
        True if the datetime matches the expression, False otherwise

    Raises:
        ValueError: if the expression is invalid
    """
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")

    fields = expr.split()
    if len(fields) != 5:
        raise ValueError(f"Expected 5 fields, got {len(fields)}")

    # Parse all fields
    try:
        parsed = [_parse_field(f, i) for i, f in enumerate(fields)]
    except ValueError:
        raise

    minute, hour, day_of_month, month, day_of_week = parsed

    # Check minute and hour
    if dt.minute not in minute:
        return False
    if dt.hour not in hour:
        return False

    # Check month
    if dt.month not in month:
        return False

    # Vixie day matching: if both day-of-month and day-of-week are restricted,
    # match if EITHER matches. If only one is restricted, match that one.
    dom_restricted = day_of_month != set(range(1, 32))
    dow_restricted = day_of_week != set(range(0, 7))

    if dom_restricted and dow_restricted:
        # Both restricted: match if either matches
        if dt.day not in day_of_month and dt.weekday() not in day_of_week:
            return False
    elif dom_restricted:
        # Only day-of-month restricted
        if dt.day not in day_of_month:
            return False
    elif dow_restricted:
        # Only day-of-week restricted
        if dt.weekday() not in day_of_week:
            return False

    return True
