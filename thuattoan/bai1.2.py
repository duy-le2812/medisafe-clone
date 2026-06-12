def doi_tien():
    n = int(input("Nhập số tiền N: "))

    coins = [500, 100, 50, 10, 5, 1]

    for coin in coins:
        if n >= coin:
            count = n // coin
            print(f"{count} {coin}")
            n = n % coin

if __name__ == "__main__":
    doi_tien()