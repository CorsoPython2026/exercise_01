from collections import Counter

lista_magazzino = ["mela", "banana", "arancia", "kiwi", "pera", "mango", "mandarino", "ananas"]
lista_spesa = []
lista_ordini = []
while True:
    a = input("Che frutta vuole signora? (q to exit): ")

    if a =="q":
        break

    if not a in lista_magazzino:
        
        ordine = input("Vuoi aggiungere questo elemento alla lista ordini? (s/n): ")
        if ordine == "s":
            lista_ordini.append(a.lower())

        print("Signora non abbiamo questo prodotto, abbiamo solo")
        for i in lista_magazzino:
            print(f"  - {i}")

        continue

    lista_spesa.append(a)
print("==============================================")

print("La lista della signora è: ")
dizionario_spesa = Counter(lista_spesa)
for chiave, valore in dizionario_spesa.items():
    print(f"  - {valore} {chiave}")
print("=================================================")

print("La lista degli ordini è: ")
for i in lista_ordini:
    print(f"  - {i}")

        