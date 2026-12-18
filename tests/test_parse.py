from datetime import UTC, datetime

import pytest

from prefixdate import Precision, normalize_date, parse, parse_parts


def test_normalize():
    assert normalize_date(None) is None
    assert normalize_date("2001") == "2001"
    assert normalize_date("27171") is None
    assert normalize_date(2001) == "2001"
    assert normalize_date(201) is None

    assert normalize_date("2001-01-") == "2001-01"
    assert normalize_date("2001-1") == "2001-01"
    assert normalize_date("2001-W19") == "2001"
    assert normalize_date("2001-05-18") == "2001-05-18"
    assert normalize_date("2001-02-31") is None
    assert normalize_date("2001-05-18", Precision.YEAR) == "2001"
    text = "2021-07-01T13:43:22.175889+00:00"
    assert normalize_date(text, Precision.MINUTE) == "2021-07-01T13:43"
    text = "2021-07-01T13:43:22.175889+06:00"
    assert normalize_date(text, Precision.MINUTE) == "2021-07-01T07:43"
    text = "2021-07-01T13:43:22.175889-08:45"
    assert normalize_date(text, Precision.MINUTE) == "2021-07-01T22:28"

    prefix = parse("2017-5-2T10:00:00")
    assert prefix.text == "2017-05-02T10:00:00"
    assert prefix == "2017-05-02T10:00:00"
    assert prefix.precision == Precision.SECOND
    prefix = parse("2017-5-2T10:00")
    assert prefix.precision == Precision.MINUTE

    text = "2017-04-04T10:30:29"
    prefix = parse(text)
    assert prefix.text == text
    assert prefix.precision == Precision.SECOND

    now = datetime.now(UTC)
    assert parse(now).dt == now
    assert parse(now.date()).text == now.date().isoformat()
    assert str(parse(2001)) == "2001"
    assert repr(parse(2001)) == f"<DatePrefix('2001', {Precision.YEAR!r})>"

    # feed a prefix to parse:
    prefix = parse(now)
    out = parse(prefix)
    assert out == prefix

    early = parse("2017-04-04T10:30:29")
    late = parse("2017-04-09T10:30:29")
    assert early < late
    assert late > early

    with pytest.raises(TypeError):
        assert late > "banana"

    assert hash(late) is not None


def test_parse_parts():
    assert parse_parts(year=None).text is None
    assert parse_parts(year=2001, month=3, day=0).text == "2001-03"
    assert parse_parts(year=2001, month="03", day="0").text == "2001-03"


def test_non_ascii_digits():
    # Arabic-Indic (U+0660-U+0669) and Extended Arabic-Indic (U+06F0-U+06F9)
    # digits are decimal digits and read like their ASCII equivalents:
    assert normalize_date("٢٠٢٤-٠١-٠١") == "2024-01-01"
    assert normalize_date("۲۰۲۴-۰۱-۰۱") == "2024-01-01"
    assert normalize_date("٢٠٢٤") == "2024"
    assert normalize_date("2024-٠١-01") == "2024-01-01"
    assert normalize_date("٢٠٢٤-٠٣-١٥T١٠:٣٠:٠٠") == "2024-03-15T10:30:00"
    assert parse("٢٠٢٤-٠٣").precision == Precision.MONTH
    assert normalize_date("٢٠٢٤-٠٢-٣١") is None
