arr = list(map(int, input("Nhập dãy số nguyên: ").split()))

n = len(arr)
for i in range(n-1):
    for j in range(n-i-1):
        if arr[j] < arr[j+1]:
            arr[j], arr[j+1] = arr[j+1], arr[j]

print("Sau khi sắp xếp giảm dần:", arr)
