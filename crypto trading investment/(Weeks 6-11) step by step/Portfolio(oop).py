import datetime

file_path = "/Users/yudhishluchmun/Desktop/crypto/crypto file/accounts.txt"
transaction_file_path = "/Users/yudhishluchmun/Desktop/crypto/crypto file/transactions.txt"
portfolio_path = "/Users/yudhishluchmun/Desktop/crypto/crypto file/portfolio.txt"


def update_portfolio(file_data, username, portfolio_dict):
    update_line = []
    updated_assets = set()


    for lines in file_data:
        file_username, asset_name, asset_quantity = lines.strip().split(",")
        quantity = float(asset_quantity)

        if file_username == username:
            if asset_name in portfolio_dict:
                update_quantity = portfolio_dict[asset_name].quantity + quantity
                update_line.append(f"{username},{asset_name},{update_quantity}\n")
                updated_assets.add(asset_name)
                del portfolio_dict[asset_name]
            else:
                update_line.append(lines)


        else:
            update_line.append(lines)

    for asset_name, asset in portfolio_dict.items():
        if asset_name not in updated_assets:
            update_line.append(f"{username},{asset_name},{asset.quantity}\n")
    return update_line


def read_portfolio_file(file_path):
    try:
        with open(file_path, "r") as file:
            data = file.readlines()
        return data
    except FileNotFoundError:
        return []


def write_portfolio_file(file_path, data):
    with open(file_path, "w") as file:
        file.writelines(data)


class Portfolio:
    def __init__(self, username):
        self.username = username
        self.dictionary = {}

    def add_asset(self, asset_name, quantity):
        if quantity <= 0:
            print("Quantity must be greater than 0")
            return
        if asset_name in self.dictionary:
            self.dictionary[asset_name].quantity += quantity
        else:
            self.dictionary[asset_name] = Asset(asset_name, quantity)
        self.save_portfolio()
        print(f'{quantity} {asset_name} added to portfolio')


    def remove_asset(self, asset_name, quantity):
        if asset_name not in self.dictionary:
            print(f'{asset_name} not in portfolio')
            return
        if  self.dictionary[asset_name].quantity >= quantity:
            self.dictionary[asset_name].quantity -= quantity
            print(f'{quantity} {asset_name} removed from portfolio')
            if self.dictionary[asset_name].quantity == 0:
                del self.dictionary[asset_name]
                print(f'{quantity} {asset_name} remove from portfolio. {asset_name} no longer exist.')

        else:
            print(f"Insufficient amount of {asset_name} to remove from portfolio")
        self.save_portfolio()

    def save_portfolio(self):

        portfolio_file_data = read_portfolio_file(portfolio_path)

        update_data = update_portfolio(portfolio_file_data, self.username, self.dictionary)

        write_portfolio_file(portfolio_path, update_data)

    def view_holding(self):

        total_price = 0
        display_lines = []
        if not self.dictionary:
            print("Portfolio is empty")

        else:
            for asset in self.dictionary.values():
                value = asset.get_value()
                print(f"{asset.name}: {asset.quantity} units, Total Value: ${value:.2f}")
                total_price += value

            print(f"Total Portfolio Value: {total_price:.2f}")

    def buy_asset(self, account, asset_name, quantity):

        if asset_name not in assets:
            print("Asset not available for purchase.")
            return

        total_cost = assets[asset_name] * quantity
        if account.balance >= total_cost:
            account.withdraw(total_cost)
            self.add_asset(asset_name, quantity)
            account.update_balance()
            self.save_transaction(account.username, asset_name, quantity, "Buy")

    def sell_asset(self, account, asset_name, quantity):

        if asset_name not in self.dictionary:
            print(f'You dont own any {asset_name} to sell')
            return

        asset = self.dictionary[asset_name]
        if asset.quantity >= quantity:
            total_revenue = asset.price * quantity
            account.deposit(total_revenue)
            self.remove_asset(asset_name, quantity)
            account.update_balance()
            self.save_transaction(account.username, asset_name, quantity, "Sell")
        else:
            print(f'Insufficient quantity of {asset_name} to sell. You have {asset.quantity}')


    @staticmethod
    def save_transaction(username, asset, quantity, action):

        with open(transaction_file_path, "a") as file:
            transaction_time = datetime.datetime.now()
            file.writelines(f'{action}: {asset} {quantity} for {username} at {transaction_time}')
            print(f'Transaction save: {action} {quantity} of {asset} for {username}')

    @staticmethod
    def view_assets(assets):

        response = f'{"Assets":<10} | {"Price":>10}\n'
        for asset, price in assets.items():
            response += f'{asset:<10} : {price:>10}\n'
        return response

