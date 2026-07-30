import re
import datetime

import dateparser

PHONE_REGEX = re.compile(r'^\+[1-9]\d{7,14}$')  # E.164: + country code + 8-15 digits total


def is_valid_phone(phone):
    if not phone:
        return False
    return bool(PHONE_REGEX.match(phone.strip()))


def parse_due_at(text):
    """Parse a freeform date/time phrase like 'tomorrow at 5pm' into a datetime.
    Returns None if nothing parseable was found (caller should treat the task
    as having no specific due time rather than failing)."""
    if not text:
        return None
    parsed = dateparser.parse(
        text,
        settings={
            'PREFER_DATES_FROM': 'future',
            'RELATIVE_BASE': datetime.datetime.now(),
        },
    )
    return parsed