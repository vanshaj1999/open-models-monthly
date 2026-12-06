from datetime import date, timedelta

from meetplan import Meeting, daily_series, format_slot, wall_time, weekly_series


def july_meeting() -> Meeting:
    return Meeting("Planning", wall_time(date(2026, 7, 6), 9, 0), minutes=45)


def test_wall_time_is_aware_and_uses_winter_offset():
    meeting = july_meeting()
    assert meeting.starts_at.utcoffset() == timedelta(hours=9, minutes=30)
    assert meeting.ends_at.hour == 9
    assert meeting.ends_at.minute == 45


def test_daily_series_keeps_the_wall_clock_in_winter():
    meetings = daily_series(july_meeting(), 4)
    assert [meeting.starts_at.day for meeting in meetings] == [6, 7, 8, 9]
    assert {meeting.starts_at.hour for meeting in meetings} == {9}
    assert {meeting.starts_at.minute for meeting in meetings} == {0}


def test_weekly_series_in_winter():
    meetings = weekly_series(july_meeting(), 3)
    assert [meeting.starts_at.day for meeting in meetings] == [6, 13, 20]
    assert {meeting.starts_at.hour for meeting in meetings} == {9}


def test_moved_to_keeps_the_time_of_day():
    meeting = july_meeting().moved_to(date(2026, 8, 3))
    assert meeting.starts_at.date() == date(2026, 8, 3)
    assert meeting.starts_at.hour == 9
    assert meeting.minutes == 45


def test_format_slot_names_the_local_zone():
    rendered = format_slot(july_meeting().starts_at)
    assert rendered.startswith("Mon 06 Jul 2026, 09:00")
    assert rendered.endswith("ACST")
