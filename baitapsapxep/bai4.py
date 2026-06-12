arr = list(map(int, input("Nhập dãy (≤6 phần tử): ").split()))

print("Bắt đầu:", arr)
for i in range(1, len(arr)):
    key = arr[i]
    j = i - 1
    while j >= 0 and arr[j] > key:
        arr[j+1] = arr[j]
        j -= 1
    arr[j+1] = key
    print(f"Sau lần chèn {i}: {arr}")

print("Kết quả cuối cùng:", arr)
