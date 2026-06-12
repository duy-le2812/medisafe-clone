arr = input("Nhập danh sách tên sinh viên (cách nhau bởi dấu cách): ").split()

arr.sort(key=str.lower)
print("Sau khi sắp xếp:", arr)
