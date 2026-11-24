"""End-to-end tests of flexible due input: the installed ``tq``, the real clock.

Times are built from the current time, so the tests do not depend on the day
they run. They avoid forms whose answer changes with the minute of the day.
"""

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest


def stored(data_home: Path) -> list[sqlite3.Row]:
    path = data_home / "tq" / "tq.db"
    if not path.exists():
        return []
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    finally:
        connection.close()


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def moment(day: datetime, hour: int, minute: int = 0) -> int:
    """Epoch seconds of ``hour:minute`` UTC on the date of ``day`` (the tests run in UTC)."""
    return int(day.replace(hour=hour, minute=minute, second=0, microsecond=0).timestamp())


def shown(when: datetime) -> str:
    """How tq writes a moment: weekday, day, month, the year if not this year, time."""
    year = f" {when.year}" if when.year != utc_now().year else ""
    return f"{when:%a} {when.day} {when:%b}{year} {when:%H:%M}"


# --- offsets ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("words", "delta"),
    [
        (["+1h30m"], timedelta(minutes=90)),
        (["in", "2", "hours"], timedelta(hours=2)),
        (["+1w"], timedelta(days=7)),
        (["IN", "45", "Minutes"], timedelta(minutes=45)),
    ],
)
def test_offsets_without_quotes(words: list[str], delta: timedelta, tq, data_home: Path) -> None:
    before = utc_now()
    result = tq("add", "call", "--due", *words)
    after = utc_now()
    assert result.returncode == 0, result.stderr
    (row,) = stored(data_home)
    due = datetime.fromtimestamp(row["due_utc"], tz=timezone.utc)
    assert before + delta - timedelta(seconds=1) <= due <= after + delta


# --- days, weekdays, times -------------------------------------------------


def test_tomorrow_with_a_time_in_any_spelling(tq, data_home: Path) -> None:
    tomorrow = utc_now() + timedelta(days=1)
    for words in (["tomorrow", "9am"], ["Tomorrow", "AT", "09:00"], ["tomorrow@9am"]):
        assert tq("add", "stand-up", "--due", *words).returncode == 0
    due_times = {row["due_utc"] for row in stored(data_home)}
    assert due_times == {moment(tomorrow, 9)}


def test_the_weekday_name_of_tomorrow_means_tomorrow(tq, data_home: Path) -> None:
    tomorrow = utc_now() + timedelta(days=1)
    name = tomorrow.strftime("%a")
    assert tq("add", "review", "--due", name, "5pm").returncode == 0
    assert tq("add", "review", "--due", name.upper()).returncode == 0  # date only: 09:00
    assert [row["due_utc"] for row in stored(data_home)] == [
        moment(tomorrow, 17),
        moment(tomorrow, 9),
    ]


def test_a_month_name_date_a_few_weeks_ahead(tq, data_home: Path) -> None:
    ahead = utc_now() + timedelta(days=40)
    month_first = f"{ahead:%b} {ahead.day}"
    day_first = f"{ahead.day} {ahead:%B}"
    assert tq("add", "taxes", "--due", *month_first.split(), "10:00").returncode == 0
    assert tq("add", "taxes", "--due", *day_first.split(), "10:00").returncode == 0
    assert {row["due_utc"] for row in stored(data_home)} == {moment(ahead, 10)}


def test_twelve_hour_times_and_named_times_mean_their_next_occurrence(tq, data_home: Path) -> None:
    now = utc_now()
    for words in (["noon"], ["12pm"], ["midnight"], ["12am"], ["5:30pm"]):
        assert tq("add", "x", "--due", *words).returncode == 0
    noon, noon_pm, midnight, midnight_am, half_five = [row["due_utc"] for row in stored(data_home)]
    assert noon == noon_pm
    assert midnight == midnight_am
    for due in (noon, midnight, half_five):
        assert now.timestamp() < due <= (now + timedelta(days=1)).timestamp() + 1


def test_a_year_first_date_with_the_t_separator_and_a_one_digit_hour(tq, data_home: Path) -> None:
    assert tq("add", "a", "--due", "2099-03-05T14:00").returncode == 0
    assert tq("add", "b", "--due", "2099/03/05", "9:30").returncode == 0
    rows = stored(data_home)
    assert rows[0]["due_utc"] == int(datetime(2099, 3, 5, 14, 0, tzinfo=timezone.utc).timestamp())
    assert rows[1]["due_utc"] == int(datetime(2099, 3, 5, 9, 30, tzinfo=timezone.utc).timestamp())


# --- several words and the separator ---------------------------------------


def test_due_words_after_the_title_and_before_it_with_a_separator(tq, data_home: Path) -> None:
    tomorrow = utc_now() + timedelta(days=1)
    first = tq("add", "call", "dentist", "--due", "tomorrow", "9am")
    second = tq("add", "--due", "tomorrow", "9am", "--", "call", "dentist")
    assert first.returncode == second.returncode == 0
    rows = stored(data_home)
    assert [row["title"] for row in rows] == ["call dentist", "call dentist"]
    assert [row["due_utc"] for row in rows] == [moment(tomorrow, 9)] * 2
    assert first.stdout.split("  ", 2)[2] == second.stdout.split("  ", 2)[2]


def test_due_words_before_the_title_without_a_separator_are_refused_before_any_prompt(
    tq, data_home: Path
) -> None:
    result = tq("add", "--due", "tomorrow", "9am", "call", "dentist")
    assert result.returncode == 1
    assert result.stdout == ""  # no "Title:" prompt was shown
    assert len(result.stderr.splitlines()) == 1
    assert "--" in result.stderr
    assert "tomorrow 9am" in result.stderr
    assert stored(data_home) == []


def test_the_due_words_stop_at_the_next_option(tq, data_home: Path) -> None:
    result = tq("add", "call", "dentist", "--due", "in", "2", "hours", "-p", "high")
    assert result.returncode == 0, result.stderr
    (row,) = stored(data_home)
    assert (row["title"], row["priority"]) == ("call dentist", 1)


# --- refusals --------------------------------------------------------------


@pytest.mark.parametrize("words", [["3/4", "10:00"], ["03.04.2026"], ["11-25"]])
def test_ambiguous_dates_are_refused_with_one_helpful_line(
    words: list[str], tq, data_home: Path
) -> None:
    result = tq("add", "review", "--due", *words)
    assert result.returncode == 1
    assert result.stdout == ""
    assert len(result.stderr.splitlines()) == 1
    assert "YYYY-MM-DD" in result.stderr
    assert "month name" in result.stderr
    assert stored(data_home) == []


@pytest.mark.parametrize("words", [["9"], ["blah", "blah"], ["tomorrow", "at", "9"], ["13pm"]])
def test_text_that_is_not_a_due_time_is_refused(words: list[str], tq, data_home: Path) -> None:
    result = tq("add", "x", "--due", *words)
    assert result.returncode == 1
    assert len(result.stderr.splitlines()) == 1
    assert stored(data_home) == []


def test_today_without_a_time_depends_on_whether_nine_has_passed(tq, data_home: Path) -> None:
    now = utc_now()
    if (now.hour == 8 and now.minute >= 58) or (now.hour == 9 and now.minute <= 2):
        pytest.skip("too close to 09:00 for a stable answer")
    result = tq("add", "x", "--due", "today")
    if now.hour < 9:
        assert result.returncode == 0, result.stderr
        assert [row["due_utc"] for row in stored(data_home)] == [moment(now, 9)]
    else:
        assert result.returncode == 1
        assert "09:00" in result.stderr
        assert "Give a time" in result.stderr
        assert stored(data_home) == []


# --- tq when ---------------------------------------------------------------


def test_when_shows_the_reading_and_adds_nothing(tq, data_home: Path) -> None:
    tomorrow = utc_now() + timedelta(days=1)
    result = tq("when", "tomorrow", "at", "9am")
    assert result.returncode == 0
    assert result.stdout == shown(tomorrow.replace(hour=9, minute=0)) + "\n"
    assert result.stderr == ""
    assert not (data_home / "tq" / "tq.db").exists()


def test_when_reports_the_same_error_as_add(tq, data_home: Path) -> None:
    previewed = tq("when", "3/4", "10:00")
    added = tq("add", "review", "--due", "3/4", "10:00")
    assert previewed.returncode == added.returncode == 1
    assert previewed.stderr == added.stderr
    assert stored(data_home) == []


def test_when_shows_local_time_in_the_users_zone(tq, tq_env: dict[str, str]) -> None:
    result = tq("when", "2099-01-01", "09:00", env={**tq_env, "TZ": "Etc/GMT-3"})
    assert result.stdout == "Thu 1 Jan 2099 09:00\n"


def test_when_without_words_is_a_usage_error(tq) -> None:
    assert tq("when").returncode == 2
