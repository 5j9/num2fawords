"""Provide functions to convert a number to Persian words."""

__version__ = '2.0.dev0'
from decimal import Decimal
from fractions import Fraction
from functools import singledispatch as _singledispatch
from itertools import chain as _chain

ONES = [
    '',
    'یک',
    'دو',
    'سه',
    'چهار',
    'پنج',
    'شش',
    'هفت',
    'هشت',
    'نه',
]

TENS = [
    '',
    '',
    'بیست',
    'سی',
    'چهل',
    'پنجاه',
    'شصت',
    'هفتاد',
    'هشتاد',
    'نود',
]

TEN_TO_TWENTY = [
    'ده',
    'یازده',
    'دوازده',
    'سیزده',
    'چهارده',
    'پانزده',
    'شانزده',
    'هفده',
    'هجده',
    'نوزده',
]

HUNDREDS = [
    '',
    'یکصد',
    'دویست',
    'سیصد',
    'چهارصد',
    'پانصد',
    'ششصد',
    'هفتصد',
    'هشتصد',
    'نهصد',
]

CLASSES = [
    '',
    ' هزار',
    ' میلیون',
    ' میلیارد',
    ' بیلیون',
    ' بیلیارد',
    ' تریلیون',
    ' تریلیارد',
    ' کادریلیون',
    ' کادریلیارد',
    ' کوینتیلیون',
    ' کوینتیلیارد',
]

DECIMAL_PLACES = ['', ' دهم', ' صدم']
DECIMAL_PLACES.extend(
    _chain.from_iterable(
        (i, ' ده' + i, ' صد' + i) for i in (i + 'م' for i in CLASSES[1:])
    )
)

_NORMALIZATION_TABLE = str.maketrans(
    'E٫۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', 'e.01234567890123456789', '_٬,+'
)


def _three_digit_words(number: int) -> str:
    """Return the word representation of 0 < number < 1000."""
    h, t, o = number // 100, number % 100 // 10, number % 10
    if h == 0 or (t == o == 0):
        w = HUNDREDS[h]
    else:
        w = HUNDREDS[h] + ' و '
    if t == 1:
        return w + TEN_TO_TWENTY[o]
    if o == 0 or t == 0:
        w += TENS[t]
    else:
        w += TENS[t] + ' و '
    return w + ONES[o]


# noinspection PyUnusedLocal
@_singledispatch
def words(
    number: float | str | Decimal | Fraction,
    *,
    positive: str = '',
    negative: str = 'منفی ',
    decimal_separator: str = ' و ',
    fraction_separator: str = ' ',
    ordinal_denominator: bool = True,
    scientific_separator: str = ' در ده به توان ',
) -> str:
    """Return the word form of number.

    If input is a string it should be in the form of a valid Python
    representation for one of the other accepted types. The only exceptions are
    that digits can be in Persian, for example words('۴۲') is valid.

    """
    raise TypeError('invalid input type for words function', number)


@words.register(str)
@words.register(Decimal)
def _(
    number: str | Decimal,
    *,
    positive: str = '',
    negative: str = 'منفی ',
    decimal_separator: str = ' و ',
    fraction_separator: str = ' ',
    ordinal_denominator: bool = True,
    scientific_separator: str = ' در ده به توان ',
) -> str:
    # Normalize the str
    number = str(number).strip().translate(_NORMALIZATION_TABLE)

    # sign
    c0 = number[:1]
    if c0 == '-':
        sign = negative
        number = number[1:]
    elif c0 == '0':
        sign = ''
    else:
        sign = positive

    numerator, slash, denominator = number.partition('/')

    if slash:
        if not denominator:
            raise ValueError('missing denominator')
        if denominator.startswith('-'):
            denominator = denominator[1:]
            sign = positive if c0 == '-' else negative
        # drop extra leading zeros
        denominator = str(int(denominator))
        if ordinal_denominator:
            return (
                sign
                + _natural_words(numerator)
                + fraction_separator
                + ordinal_words(denominator)
            )
        return (
            sign
            + _natural_words(numerator)
            + fraction_separator
            + _natural_words(denominator)
        )
    return sign + _exp_words(
        numerator,
        positive,
        negative,
        decimal_separator,
        scientific_separator,
    )


# noinspection PyUnusedLocal
@words.register(Fraction)
def _(
    number: Fraction,
    *,
    positive: str = '',
    negative: str = 'منفی ',
    decimal_separator: str = ' و ',
    fraction_separator: str = ' ',
    ordinal_denominator: bool = True,
    scientific_separator: str = ' در ده به توان ',
) -> str:
    numerator = number.numerator
    if numerator < 0:
        sign = negative
        numerator = str(numerator)[1:]
    else:
        sign = positive
        numerator = str(numerator)
    if ordinal_denominator:
        return (
            sign
            + _natural_words(numerator)
            + fraction_separator
            + ordinal_words(number.denominator)  # denominator has no sign
        )
    return (
        sign
        + _natural_words(numerator)
        + fraction_separator
        + _natural_words(str(number.denominator))  # denominator has no sign
    )


# noinspection PyUnusedLocal
@words.register(int)
def _(
    number: int,
    *,
    positive: str = '',
    negative: str = 'منفی ',
    decimal_separator: str = ' و ',
    fraction_separator: str = ' ',
    ordinal_denominator: bool = True,
    scientific_separator: str = ' در ده به توان ',
) -> str:
    """Return the fa-word form for the given int."""
    if number == 0:
        return 'صفر'
    if number < 0:
        return negative + _natural_words(str(number)[1:])
    return positive + _natural_words(str(number))


# noinspection PyUnusedLocal
@words.register(float)
def _(
    number: float,
    *,
    positive: str = '',
    negative: str = 'منفی ',
    decimal_separator: str = ' و ',
    fraction_separator: str = ' ',
    ordinal_denominator: bool = True,
    scientific_separator: str = ' در ده به توان ',
) -> str:
    """Return the fa-word form for the given float."""
    if number == 0:
        return 'صفر'
    str_num = str(number)
    if number < 0:
        return negative + _exp_words(
            str_num[1:],
            positive,
            negative,
            decimal_separator,
            scientific_separator,
        )
    return positive + _exp_words(
        str_num,
        positive,
        negative,
        decimal_separator,
        scientific_separator,
    )


def _exp_words(
    number: str,
    positive: str,
    negative: str,
    decimal_separator: str,
    scientific_separator: str,
) -> str:
    # exponent
    base, e, exponent = number.partition('e')
    if exponent:
        return (
            _point_words(base, decimal_separator=decimal_separator)
            + scientific_separator
            + words(int(exponent), positive=positive, negative=negative)
        )
    return _point_words(base, decimal_separator=decimal_separator)


def _point_words(number: str, decimal_separator: str) -> str:
    before_p, _, after_p = number.partition('.')
    if not (before_p or after_p):
        raise ValueError('no digits in input')
    integer = before_p.lstrip('0') or '0'
    if not after_p.strip('0'):
        return _natural_words(integer)
    fraction = _natural_words(after_p) + DECIMAL_PLACES[len(after_p)]
    if integer == '0':
        return fraction
    return _natural_words(integer) + decimal_separator + fraction


def _natural_words(str_num: str) -> str:
    if str_num == '0':
        return 'صفر'
    length = len(str_num)
    if length > len(CLASSES) * 3:
        raise ValueError('out of range')

    modulo_3 = length % 3
    if modulo_3:
        str_num = '0' * (3 - modulo_3) + str_num
        length += 3 - modulo_3

    groups = length // 3
    group = groups
    natural_words = ''
    while group > 0:
        three_digit = str_num[group * 3 - 3 : group * 3]
        word3 = _three_digit_words(int(three_digit))
        if word3 and group != groups:
            if natural_words:
                natural_words = (
                    word3 + CLASSES[groups - group] + ' و ' + natural_words
                )
            else:
                natural_words = word3 + CLASSES[groups - group]
        else:
            natural_words = word3 + natural_words
        group -= 1

    return natural_words


def ordinal_words(
    number: float | str | Decimal | Fraction,
    *,
    positive: str = '',
    negative: str = 'منفی ',
) -> str:
    """Return the number converted to ordinal words form."""
    integer = int(number)
    if not isinstance(number, str) and integer != number:
        raise ValueError('ordinal_words requires an integer value', number)
    w = words(integer, positive=positive, negative=negative)
    if w[-2:] == 'سه':
        return w[:-2] + 'سوم'
    if w.endswith('سی'):
        return w + '\u200cام'
    return w + 'م'


def change_defaults(
    *,
    positive: str = '',
    negative: str = 'منفی ',
    decimal_separator: str = ' و ',
    fraction_separator: str = ' ',
    ordinal_denominator: bool = True,
    scientific_separator: str = ' در ده به توان ',
) -> None:
    """Change the default options of words and ordinal_words.

    Options that are not passed keep their current values.
    """
    defaults = {
        'positive': positive,
        'negative': negative,
        'decimal_separator': decimal_separator,
        'fraction_separator': fraction_separator,
        'ordinal_denominator': ordinal_denominator,
        'scientific_separator': scientific_separator,
    }
    change_defaults.__kwdefaults__ = defaults
    for func in words.registry.values():
        func.__kwdefaults__ = defaults.copy()
    ordinal_words.__kwdefaults__ = {
        'positive': positive,
        'negative': negative,
    }
