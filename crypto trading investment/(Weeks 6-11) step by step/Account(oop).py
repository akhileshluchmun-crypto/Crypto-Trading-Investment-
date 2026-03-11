
file_path = "/Users/yudhishluchmun/Desktop/crypto/crypto file/accounts.txt"
transaction_file_path = "/Users/yudhishluchmun/Desktop/crypto/crypto file/transactions.txt"
portfolio_path = "/Users/yudhishluchmun/Desktop/crypto/crypto file/portfolio.txt"



class Account:
    def __init__(self, username, password, balance):
        self.username = username
        self.password = password
        self.balance = balance


    def deposit(self, amount):
        self.balance += amount
        print(f'{amount} has been deposited. New balance is {self.balance:.2f} .')

    def withdraw(self, amount):
        if self.balance >= amount:
            self.balance -= amount
            print(f'{amount} has been withdrawn. New balance is {self.balance:.2f} .')
        else:
            print("Withdrawal failed due to insufficient funds")

    def update_balance(self):
        try:
            with open(file_path, "r") as file:
                open_account = file.readlines()
        except FileNotFoundError:
            print("accounts.txt file not found")
            return

        account_change = []
        for line in open_account:
            acc_detail = line.strip().split(",")
            acc_username = acc_detail[0]
            acc_password = acc_detail[1]
            acc_balance = acc_detail[2]

            if acc_username == self.username:
                account_change.append(f'{self.username}, {self.password}, {self.balance}\n')
            else:
                account_change.append(line)
        try:
            with open(file_path, "w") as file:
                file.writelines(account_change)
        except FileNotFoundError:
            print("account.txt file not found")

    @staticmethod
    def create_account(username, password, initial_deposit):

        account = Account(username, password, initial_deposit)
        portfolio = Portfolio(username)
        with open(file_path,"a") as file:
            file.writelines(f'{username},{password},{initial_deposit:.2f}\n')
            print(f'{username} account created. Your current balance is {initial_deposit:.2f}')
            return account, portfolio

    @staticmethod
    def login(username, password):

        try:
            with open(file_path,"r") as file:
                accounts = file.readlines()
            for account in accounts:
                user, passwrd, balance = [field.strip() for field in account.split(",")]
                if user == username and passwrd == password:
                    print("You have successfully log in. ")
                    return Account(username, password, float(balance)), Portfolio(username)
            print("Invalid username or password.")
        except FileNotFoundError:
            print("Account does not exist. Please sign up first.")
            return None, None