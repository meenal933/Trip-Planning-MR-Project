from z3 import *

solver = Solver()

# Museum timing
museum_start = 600
museum_end = 720

# Park timing
park_start = 690
park_end = 840

# Ordering constraint
solver.add(museum_end <= park_start)

result = solver.check()

print("Verification result:", result)

if result == sat:
    print("P1 satisfied: Museum before park.")
else:
    print("P1 violated.")