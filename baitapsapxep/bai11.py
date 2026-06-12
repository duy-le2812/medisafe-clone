arr = list(map(int, input("Nhập dãy số nguyên: ").split()))

bub = arr.copy()
n = len(bub)
for i in range(n-1):
    for j in range(n-i-1):
        if bub[j] > bub[j+1]:
            bub[j], bub[j+1] = bub[j+1], bub[j]

ins = arr.copy()
for i in range(1, len(ins)):
    key = ins[i]
    j = i - 1
    while j >= 0 and ins[j] > key:
        ins[j+1] = ins[j]
        j -= 1
    ins[j+1] = key

print("Kết quả Bubble Sort:", bub)
print("Kết quả Insertion Sort:", ins)
print("Kết quả giống nhau:", bub == ins)
