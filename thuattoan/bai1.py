def generate_ab_strings(n):
    result = [''] * n

    def generate(index):
        if index == n:
            print("".join(result), end=" ")
            return

        result[index] = 'A'
        generate(index + 1)

        result[index] = 'B'
        generate(index + 1)

    generate(0)

if __name__ == "__main__":
    n = int(input("Nhập n (1 <= n <= 10): "))
    generate_ab_strings(n)