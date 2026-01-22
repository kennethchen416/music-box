# Alternative timing method using timeit module (commented out)
# Note: timeit.timeit() returns cumulative CPU time in seconds for the interpreter
# This approach is commented out in favor of the time.time() method below
# import timeit
# start = timeit.timeit()
# while (timeit.timeit() - start) < 2:
#     pass
# end = timeit.timeit()
# print(end - start)

# Import time library for measuring elapsed time
import time

# Record the current time in seconds since epoch (January 1, 1970)
start = time.time()
# Loop/busy-wait for approximately 2 seconds
# The pass statement does nothing, so CPU just cycles without performing useful work
while time.time() - start < 2:
    pass
# Record the end time after 2 seconds have elapsed
end = time.time()

# Print the actual elapsed time (should be approximately 2 seconds)
# This demonstrates how long the busy-wait loop actually takes
print(end - start)
