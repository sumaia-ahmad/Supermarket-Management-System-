from decimal import Decimal, InvalidOperation


class ApiError(Exception):
    """An error with a message that is safe to show to the user."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def get_text(data, field, label, max_length, required=True):
    value = data.get(field)
    text = value.strip() if isinstance(value, str) else ''
    if required and not text:
        raise ApiError(f'{label} is required')
    if len(text) > max_length:
        raise ApiError(f'{label} is too long (max {max_length} characters)')
    return text or None


def to_money(value, label, allow_empty=False):
    """A price or amount: a number, not negative, at most 2 decimal places."""
    if value in (None, ''):
        if allow_empty:
            return None
        raise ApiError(f'{label} is required')
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        raise ApiError(f'{label} must be a number') from None
    if not number.is_finite() or number < 0:
        raise ApiError(f'{label} cannot be negative')
    if number.as_tuple().exponent < -2:
        raise ApiError(f'{label} can have at most 2 decimal places')
    return number


def to_whole_number(value, label, minimum=0):
    """A count such as a quantity: a whole number, at least `minimum`."""
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ApiError(f'{label} must be a whole number')
    try:
        number = int(value)
    except ValueError:
        raise ApiError(f'{label} must be a whole number') from None
    if number < minimum:
        raise ApiError(f'{label} must be at least {minimum}')
    return number


def to_percent(value, label):
    if value in (None, ''):
        return Decimal('0')
    number = to_money(value, label)
    if number > 100:
        raise ApiError(f'{label} cannot be more than 100%')
    return number
