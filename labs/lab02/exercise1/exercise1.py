# Lab 02 Exercise 1: Mall Parking

import math

# Car 1
plate1 = "WXY 1234"
entry_hour1 = 8
entry_minute1 = 50
exit_hour1 = 9
exit_minute1 = 2

entry_in_minutes1 = entry_hour1 * 60 + entry_minute1
exit_in_minutes1 = exit_hour1 * 60 + exit_minute1
minutes_parked1 = exit_in_minutes1 - entry_in_minutes1

if minutes_parked1 <= 15:
    fee1 = 0
else:
    extra_hours1 = math.ceil((minutes_parked1 - 60) / 60)
    fee1 = 3 + extra_hours1 * 2
    if fee1 > 20:
        fee1 = 20

print(f"{plate1}: {minutes_parked1} min, RM{fee1:.2f}")

# Car 2
plate2 = "BKT 88"
entry_hour2 = 10
entry_minute2 = 0
exit_hour2 = 12
exit_minute2 = 30

entry_in_minutes2 = entry_hour2 * 60 + entry_minute2
exit_in_minutes2 = exit_hour2 * 60 + exit_minute2
minutes_parked2 = exit_in_minutes2 - entry_in_minutes2

if minutes_parked2 <= 15:
    fee2 = 0
else:
    extra_hours2 = math.ceil((minutes_parked2 - 60) / 60)
    fee2 = 3 + extra_hours2 * 2
    if fee2 > 20:
        fee2 = 20

print(f"{plate2}: {minutes_parked2} min, RM{fee2:.2f}")

# Car 3
plate3 = "SAB 7701"
entry_hour3 = 9
entry_minute3 = 15
exit_hour3 = 20
exit_minute3 = 40

entry_in_minutes3 = entry_hour3 * 60 + entry_minute3
exit_in_minutes3 = exit_hour3 * 60 + exit_minute3
minutes_parked3 = exit_in_minutes3 - entry_in_minutes3

if minutes_parked3 <= 15:
    fee3 = 0
else:
    extra_hours3 = math.ceil((minutes_parked3 - 60) / 60)
    fee3 = 3 + extra_hours3 * 2
    if fee3 > 20:
        fee3 = 20

print(f"{plate3}: {minutes_parked3} min, RM{fee3:.2f}")
