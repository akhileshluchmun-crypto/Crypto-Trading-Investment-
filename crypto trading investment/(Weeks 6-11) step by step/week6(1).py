
def create_account():
    username = input("Username :")
    password = input("Password :")
    initial_deposit = float(input("Deposit amount :"))

    try:
        with open("/Users/yudhishluchmun/Desktop/crypto/crypto file/accounts.txt", "a") as file:
            file.write(f"{username}, {password}, {initial_deposit:.2f}\n")

        print(f'Welcome {username}. Your current balance is {initial_deposit:.2f}')

    except FileNotFoundError:
        print("Error occurred when accessing file. Please try again later")

if __name__ == '__main__':
    create_account()



