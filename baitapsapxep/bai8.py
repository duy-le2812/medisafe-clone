arr = input("Nhập danh sách từ vựng (cách nhau bởi dấu cách): ").split()

for i in range(1, len(arr)):
    key = arr[i]
    j = i - 1
    while j >= 0 and arr[j].lower() > key.lower():
        arr[j+1] = arr[j]
        j -= 1
    arr[j+1] = key

print("Sau khi sắp xếp:", arr)
