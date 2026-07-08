arr = list(map(int, input("Nhập dãy số nguyên: ").split()))

for i in range(1, len(arr)):
    key = arr[i]
    j = i - 1
    while j >= 0 and arr[j] < key:
        arr[j+1] = arr[j]
        j -= 1
    arr[j+1] = key

print("Sau khi sắp xếp (Insertion, giảm dần):", arr)
