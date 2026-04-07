a = [1,2,3,4,"5",6]
somma = 0
for i in a:
    try:
        somma += i
    except Exception as error:
        print(error)
        print(f"Non posso sommare {i} alla somma")

print(f"La somma totale è: {somma}")
