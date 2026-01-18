# import timeit
# start = timeit.timeit()
# while (timeit.timeit() - start) < 2:
#     pass
# end = timeit.timeit()
# print(end - start)
import time

start = time.time()
while time.time() - start < 2:
    pass
end = time.time()

print(end - start)
