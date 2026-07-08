arr = list(map(int, input("Nhập danh sách điểm: ").split()))

arr.sort()
print("Sau khi sắp xếp:", arr)
print("Điểm thấp nhất:", arr[0])
print("Điểm cao nhất:", arr[-1])
