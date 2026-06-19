FILE_NAME = "products.txt"

def add_product():

    try:
        code = input("Nhập mã sản phẩm: ")
        name = input("Nhập tên sản phẩm: ")
        price = float(input("Nhập giá sản phẩm: "))

        with open(FILE_NAME, 'a', encoding='utf-8') as f:
            f.write(f"{code};{name};{price}\n")

        print("Thêm sản phẩm thành công!")

    except ValueError:
        print("Lỗi: Giá sản phẩm phải là một con số. Vui lòng thử lại.")
    except Exception as e:
        print(f"Đã xảy ra lỗi không xác định: {e}")


def get_products_from_file():

    products = []
    try:
        with open(FILE_NAME, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    parts = line.strip().split(';')
                    if len(parts) == 3:
                        product = {
                            "code": parts[0],
                            "name": parts[1],
                            "price": float(parts[2])
                        }
                        products.append(product)
    except FileNotFoundError:
        pass
    except Exception as e:
        print(f"Lỗi khi đọc file: {e}")

    return products

def display_products():

    print("\n--- DANH SÁCH SẢN PHẨM ---")
    products = get_products_from_file()

    if not products:
        print("Danh sách sản phẩm trống.")
        return

    print(f"{'Mã SP':<10} | {'Tên Sản Phẩm':<25} | {'Giá'}")
    print("-" * 50)

    for p in products:
        print(f"{p['code']:<10} | {p['name']:<25} | {p['price']:,.0f} VNĐ")


def sort_and_display_products():

    print("\n--- DANH SÁCH SẢN PHẨM (SẮP XẾP THEO GIÁ GIẢM DẦN) ---")
    products = get_products_from_file()

    if not products:
        print("Danh sách sản phẩm trống.")
        return

    sorted_products = sorted(products, key=lambda p: p['price'], reverse=True)

    print(f"{'Mã SP':<10} | {'Tên Sản Phẩm':<25} | {'Giá'}")
    print("-" * 50)

    for p in sorted_products:
        print(f"{p['code']:<10} | {p['name']:<25} | {p['price']:,.0f} VNĐ")


def main():

    while True:
        print("\n===== MENU QUẢN LÝ SẢN PHẨM =====")
        print("1. Thêm sản phẩm mới")
        print("2. Hiển thị danh sách sản phẩm")
        print("3. Sắp xếp sản phẩm theo giá giảm dần")
        print("4. Thoát chương trình")
        choice = input("Mời bạn chọn chức năng (1-4): ")

        if choice == '1':
            add_product()
        elif choice == '2':
            display_products()
        elif choice == '3':
            sort_and_display_products()
        elif choice == '4':
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn lại.")

if __name__ == "__main__":
    main()