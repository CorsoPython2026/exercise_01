from datetime import datetime

a = [i for i in range(20) if i%2==0]
print(a)

b = []
for i in range(20):
    if i%2 == 0:
        b.append(i)
print(b)