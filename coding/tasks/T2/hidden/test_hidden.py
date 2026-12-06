from datetime import date, datetime, timedelta, timezone

from meetplan import Meeting, daily_series, shift_days, wall_time, weekly_series
from meetplan.timeframes import zone


def test_daily_series_keeps_wall_clock_across_dst_start():
    first = Meeting("Standup", wall_time(date(2026, 10, 2), 9, 0))
    meetings = daily_series(first, 4)
    assert [meeting.starts_at.strftime("%Y-%m-%d %H:%M") for meeting in meetings] == [
        "2026-10-02 09:00",
        "2026-10-03 09:00",
        "2026-10-04 09:00",
        "2026-10-05 09:00",
    ]


def test_a_day_step_is_23_hours_over_spring_forward():
    first = Meeting("Standup", wall_time(date(2026, 10, 2), 9, 0))
    stamps = [meeting.starts_at.astimezone(timezone.utc) for meeting in daily_series(first, 4)]
    gaps = [later - earlier for earlier, later in zip(stamps, stamps[1:])]
    assert gaps == [
        timedelta(hours=24),
        timedelta(hours=23),
        timedelta(hours=24),
    ]


def test_shift_one_day_lands_on_the_next_date_at_the_same_hour():
    start = wall_time(date(2026, 10, 3), 12, 0)
    moved = shift_days(start, 1)
    assert moved.date() == date(2026, 10, 4)
    assert (moved.hour, moved.minute) == (12, 0)
    assert moved.utcoffset() == timedelta(hours=10, minutes=30)


def test_shift_a_week_keeps_the_wall_clock():
    start = wall_time(date(2026, 10, 1), 15, 30)
    moved = shift_days(start, 7)
    assert moved.date() == date(2026, 10, 8)
    assert (moved.hour, moved.minute) == (15, 30)
    assert moved.tzinfo == zone()


def test_weekly_series_keeps_wall_clock_over_dst_start():
    first = Meeting("Review", wall_time(date(2026, 10, 1), 15, 0))
    meetings = weekly_series(first, 2)
    assert [meeting.starts_at.hour for meeting in meetings] == [15, 15]
    assert [meeting.starts_at.date() for meeting in meetings] == [
        date(2026, 10, 1),
        date(2026, 10, 8),
    ]
