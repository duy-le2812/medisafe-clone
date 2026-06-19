arr = list(map(int, input("Nhập dãy (≤6 phần tử): ").split()))

step = 0
for i in range(len(arr)-1):
    for j in range(len(arr)-i-1):
        if arr[j] > arr[j+1]:
            arr[j], arr[j+1] = arr[j+1], arr[j]
            step += 1
            print(f"Hoán đổi #{step}: {arr}")

print("Kết quả cuối cùng:", arr)
