from collections.abc import Callable
from decimal import Decimal
from fractions import Fraction
from math import pi
from typing import Any

from pytest import mark, param, raises

from num2fawords import change_defaults, ordinal_words, words


@mark.parametrize(
    ('number', 'expected'),
    [
        (0, 'صفر'),
        ('0', 'صفر'),
        (1, 'یک'),
        (2, 'دو'),
        (3, 'سه'),
        (4, 'چهار'),
        (5, 'پنج'),
        (6, 'شش'),
        (7, 'هفت'),
        (8, 'هشت'),
        (9, 'نه'),
        (10, 'ده'),
        (11, 'یازده'),
        (12, 'دوازده'),
        (13, 'سیزده'),
        (14, 'چهارده'),
        (15, 'پانزده'),
        (16, 'شانزده'),
        (17, 'هفده'),
        (18, 'هجده'),
        (19, 'نوزده'),
        (20, 'بیست'),
        (21, 'بیست و یک'),
        (22, 'بیست و دو'),
        (23, 'بیست و سه'),
        (24, 'بیست و چهار'),
        (29, 'بیست و نه'),
        (30, 'سی'),
        (35, 'سی و پنج'),
        (44, 'چهل و چهار'),
        (57, 'پنجاه و هفت'),
        (61, 'شصت و یک'),
        (78, 'هفتاد و هشت'),
        (80, 'هشتاد'),
        (93, 'نود و سه'),
        (100, 'یکصد'),
        (101, 'یکصد و یک'),
        (1235, 'یک هزار و دویست و سی و پنج'),
        (
            99999999,
            'نود و نه میلیون و نهصد و نود و نه هزار و نهصد و نود و نه',
        ),
        (
            999999999999999999,
            (
                'نهصد و نود و نه بیلیارد'
                ' و نهصد و نود و نه بیلیون'
                ' و نهصد و نود و نه میلیارد'
                ' و نهصد و نود و نه میلیون'
                ' و نهصد و نود و نه هزار'
                ' و نهصد و نود و نه'
            ),
        ),
    ],
)
def test_non_negative(number: int, expected: str) -> None:
    assert words(number) == expected


@mark.parametrize(
    ('number', 'expected'),
    [
        (0, 'صفرم'),
        ('0', 'صفرم'),
        (1, 'یکم'),
        (2, 'دوم'),
        (3, 'سوم'),
        (4, 'چهارم'),
        (5, 'پنجم'),
        (6, 'ششم'),
        (7, 'هفتم'),
        (8, 'هشتم'),
        (9, 'نهم'),
        (10, 'دهم'),
        (11, 'یازدهم'),
        (12, 'دوازدهم'),
        (13, 'سیزدهم'),
        (14, 'چهاردهم'),
        (15, 'پانزدهم'),
        (16, 'شانزدهم'),
        (17, 'هفدهم'),
        (18, 'هجدهم'),
        (19, 'نوزدهم'),
        (20, 'بیستم'),
        (21, 'بیست و یکم'),
        (22, 'بیست و دوم'),
        (23, 'بیست و سوم'),
        (24, 'بیست و چهارم'),
        (111, 'یکصد و یازدهم'),
        (1999, 'یک هزار و نهصد و نود و نهم'),
        (10666, 'ده هزار و ششصد و شصت و ششم'),
        (999555, 'نهصد و نود و نه هزار و پانصد و پنجاه و پنجم'),
        (1000000, 'یک میلیونم'),
    ],
)
def test_non_negative_ordinal_words(number: int, expected: str) -> None:
    assert ordinal_words(number) == expected


@mark.parametrize(
    ('number', 'expected'),
    [
        (0.0, 'صفر'),
        ('0.0', 'صفر'),
        (1.0, 'یک'),
        param(1.1, 'یک و یک دهم', id='1.1'),
        param(1.100, 'یک و یک دهم', id='1.100'),
        (0.001, 'یک هزارم'),
        (0.1001, 'یک هزار و یک ده هزارم'),
        (5.45, 'پنج و چهل و پنج صدم'),
        param(1e-3, 'یک هزارم', id='1e-3'),
        ('1e-3', 'یک در ده به توان منفی سه'),
        ('1E-3', 'یک در ده به توان منفی سه'),
        param(1e-6, 'یک در ده به توان منفی شش', id='1e-6'),
        param(0.000001, 'یک در ده به توان منفی شش', id='0.000001'),
        ('0.000001', 'یک میلیونم'),
        (0.0000011, 'یک و یک دهم در ده به توان منفی شش'),
        ('0.0000011', 'یازده ده میلیونم'),
        (0.00000111, 'یک و یازده صدم در ده به توان منفی شش'),
        ('0.00000111', 'یکصد و یازده صد میلیونم'),
        (0.000001111, 'یک و یکصد و یازده هزارم در ده به توان منفی شش'),
        ('0.000001111', 'یک هزار و یکصد و یازده میلیاردم'),
    ],
)
def test_float(number: float | str, expected: str) -> None:
    assert words(number) == expected


@mark.parametrize(
    ('number', 'expected'),
    [
        ('42', 'چهل و دو'),
        ('\t\n 42 \n\t', 'چهل و دو'),
        ('3.14', 'سه و چهارده صدم'),
        ('+1.1', 'مثبت یک و یک دهم'),
        ('1e2', 'یک در ده به توان دو'),
        ('1E2', 'یک در ده به توان دو'),
    ],
)
def test_str_input(number: str, expected: str) -> None:
    if number == '+1.1':
        assert words(number, positive='مثبت ') == expected
    else:
        assert words(number) == expected


@mark.parametrize(
    ('number', 'expected'),
    [
        (Decimal('3.0'), 'سه'),
        (Decimal('-3.14'), 'منفی سه و چهارده صدم'),
    ],
)
def test_decimal_input(number: Decimal, expected: str) -> None:
    assert words(number) == expected


def test_decimal_precision() -> None:
    beyond_float = words(Decimal(str(pi) + '238'))

    assert beyond_float != words(pi)
    assert beyond_float.endswith('')


def test_decimal_float_rejected() -> None:
    with raises(ValueError):
        words(Decimal(1.1))  # noqa: RUF032


def test_unsupported_input_type() -> None:
    with raises(TypeError):
        # pyrefly: ignore[bad-argument-type]
        words([])


@mark.parametrize(
    ('number', 'expected'),
    [
        (Fraction(16, -10), 'منفی هشت پنجم'),
        (Fraction(Decimal('1.1')), 'یازده دهم'),
        ('-8/4', 'منفی هشت چهارم'),
        (Fraction(0, 1), 'صفر یکم'),
        ('0/1', 'صفر یکم'),
    ],
)
def test_fractions(number: Fraction | str, expected: str) -> None:
    assert words(number) == expected


@mark.parametrize(
    ('number', 'expected'),
    [
        ('۱', 'یک'),
        ('۱٫۱', 'یک و یک دهم'),
        ('۱٬۰۰۰', 'یک هزار'),
    ],
)
def test_persian_numbers(number: str, expected: str) -> None:
    assert words(number) == expected


def test_negative_numbers() -> None:
    assert ordinal_words(-5) == 'منفی پنجم'
    assert words(-5) == 'منفی پنج'
    assert words('-5.5') == 'منفی پنج و پنج دهم'


def test_negative_float() -> None:
    assert words(-1.1) == 'منفی یک و یک دهم'


@mark.parametrize(
    ('number', 'expected'),
    [
        (0, 'صفر'),
        (7, 'مثبت هفت'),
        (Fraction('1/2'), 'مثبت یک دوم'),
        ('1.1e+9', 'مثبت یک و یک دهم در ده به توان مثبت نه'),
        (1.1e9, 'مثبت یک میلیارد و یکصد میلیون'),
    ],
)
def test_positive(number: Fraction | float | str, expected: str) -> None:
    assert words(number, positive='مثبت ') == expected


@mark.parametrize(
    ('number', 'expected'),
    [
        (-2, 'منهای دو'),
        ('-2', 'منهای دو'),
        (-1.1, 'منهای یک و یک دهم'),
        ('-1.1', 'منهای یک و یک دهم'),
        (-1.1e-06, 'منهای یک و یک دهم در ده به توان منهای شش'),
        ('-1/2', 'منهای یک دوم'),
        (Fraction(1, -2), 'منهای یک دوم'),
    ],
)
def test_negative(number: str | float, expected: str) -> None:
    assert words(number, negative='منهای ') == expected


@mark.parametrize(
    ('number', 'kwargs', 'expected'),
    [
        (
            '1/2',
            {'fraction_separator': ' تقسیم بر ', 'ordinal_denominator': False},
            'یک تقسیم بر دو',
        ),
        (
            Fraction(4, -8),
            {
                'negative': 'منهای ',
                'fraction_separator': ' تقسیم بر ',
                'ordinal_denominator': False,
            },
            'منهای یک تقسیم بر دو',
        ),
    ],
)
def test_fraction_separator(
    number: str | Fraction, kwargs: Any, expected: str
) -> None:
    assert words(number, **kwargs) == expected


@mark.parametrize(
    'number',
    [1.1e-9, '1.1e-9'],
)
def test_scientific_separator(number: float | str) -> None:
    assert (
        words(
            number,
            scientific_separator=' ضربدر ده به قوهٔ ',
        )
        == 'یک و یک دهم ضربدر ده به قوهٔ منفی نه'
    )


@mark.parametrize(
    'number',
    ['1/2', Fraction(1, 2)],
)
def test_scientific_fraction_separator(number: str | Fraction) -> None:
    assert (
        words(
            number,
            fraction_separator=' تقسیم بر ',
            ordinal_denominator=False,
        )
        == 'یک تقسیم بر دو'
    )


def test_change_defaults() -> None:
    change_defaults(positive='مثبت ', negative='منهای ')
    assert words('-۹') == 'منهای نه'
    assert words('+۹') == 'مثبت نه'

    change_defaults(decimal_separator=' ممیز ')
    assert words(1.1) == 'مثبت یک ممیز یک دهم'

    change_defaults(fraction_separator=' روی ', ordinal_denominator=False)
    assert words('-1/10') == 'منهای یک روی ده'

    change_defaults(scientific_separator=' در ده به نمای ')
    assert words('1e2') == 'مثبت یک در ده به نمای مثبت دو'

    # Restore defaults.
    change_defaults(
        positive='',
        negative='منفی ',
        decimal_separator=' و ',
        fraction_separator=' ',
        ordinal_denominator=True,
        scientific_separator=' در ده به توان ',
    )

    assert words(1.1) == 'یک و یک دهم'
    assert words('1/2') == 'یک دوم'
    assert words('1e2') == 'یک در ده به توان دو'


def test_value_errors() -> None:
    with raises(ValueError):
        words(1234567890123456789012345678901234567)


@mark.parametrize(
    ('number', 'expected'),
    [
        ('1.00', 'یک'),
        (Decimal('3.00'), 'سه'),
        (Decimal('-3.00'), 'منفی سه'),
        ('0.00', 'صفر'),
        ('000', 'صفر'),
        ('.5', 'پنج دهم'),
    ],
)
def test_zero_padding(number: str | Decimal, expected: str) -> None:
    assert words(number) == expected


@mark.parametrize('number', ['', '.', '-'])
def test_input_without_digits(number: str) -> None:
    with raises(ValueError):
        words(number)


@mark.parametrize(
    ('number', 'expected'),
    [
        (30, 'سی\u200cام'),
        (130, 'یکصد و سی\u200cام'),
        (-30, 'منفی سی\u200cام'),
        (33, 'سی و سوم'),
    ],
)
def test_ordinal_thirty(number: int, expected: str) -> None:
    assert ordinal_words(number) == expected


@mark.parametrize('number', [1.9, -0.5, Decimal('2.5'), Fraction(1, 2), '1.9'])
def test_ordinal_rejects_non_integers(number: float | str) -> None:
    with raises(ValueError):
        ordinal_words(number)


@mark.parametrize('number', [3.0, Decimal('3.00'), Fraction(3, 1)])
def test_ordinal_accepts_integral_values(number: float) -> None:
    assert ordinal_words(number) == 'سوم'


@mark.parametrize('number', ['1/', '-1/'])
def test_missing_denominator(number: str) -> None:
    with raises(ValueError):
        words(number)


@mark.parametrize('number', ['1/0', '۱/۰', '1/00'])
def test_zero_denominator(number: str) -> None:
    assert words(number) == 'یک صفرم'


@mark.parametrize(
    ('number', 'expected'),
    [('۰', 'صفر'), ('۱٫۰۰', 'یک'), ('۰/۲', 'صفر دوم')],
)
def test_persian_zero(number: str, expected: str) -> None:
    assert words(number) == expected


@mark.parametrize(
    ('number', 'expected'),
    [
        ('1/-2', 'منفی یک دوم'),
        ('-1/-2', 'یک دوم'),
        ('۱/-۲', 'منفی یک دوم'),
    ],
)
def test_negative_denominator(number: str, expected: str) -> None:
    assert words(number) == expected


@mark.parametrize('func', [words, ordinal_words, change_defaults])
def test_options_are_keyword_only(func: Callable) -> None:
    args = ('+',) if func is change_defaults else (1, '+')
    with raises(TypeError):
        func(*args)
