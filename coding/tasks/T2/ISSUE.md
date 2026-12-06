# Meetings drift by an hour after the clocks change

Our team books a 9:00 standup every day and generates the next few days with
this package. The bookings were fine all winter.

Since daylight saving started in Adelaide, generated meetings on the changeover
day and after appear at 10:00 instead of 9:00, and the weekly review moved
from 15:00 to 16:00. Old bookings still display correctly.

We expected each generated day to keep its local time and change only the date.
