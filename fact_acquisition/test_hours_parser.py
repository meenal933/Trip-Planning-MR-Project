from opening_hours import OpeningHours
from datetime import datetime

hours = OpeningHours(
    "Mo-Fr 09:00-18:00; Sa 10:00-16:00; Su closed"
)

test_time = datetime(2026, 11, 30, 10, 30)

print("Is open:", hours.is_open(test_time))