
import os
import datetime
import sqlite3
import requests

#Relative paths for the account, transaction and portfolio text file
script_direction = os.path.dirname(__file__)
account_file_path = os.path.join(script_direction, "crypto_file", "accounts.txt")
transaction_file_path = os.path.join(script_direction, "crypto_file", "transactions.txt")
portfolio_file_path = os.path.join(script_direction, "crypto_file", "transactions.txt")
#Directory is created for files if it does not exist
os.makedirs(os.path.dirname(account_file_path), exist_ok=True)


class Account:
    def __init__(self, username, password, balance):
        self.username = username
        self.password = password
        self.balance = balance


    def deposit(self, amount):
        #Function to add money to the account
        self.balance += amount
        print(f'{amount} has been deposited. New balance is {self.balance:.2f} .')



    def withdraw(self, amount):
        # Function to remove money to the account
        if self.balance >= amount:
            self.balance -= amount
            print(f'{amount} has been withdrawn. New balance is {self.balance:.2f} .')
        else:
            print("Withdrawal failed due to insufficient funds")

    def update_balance(self):
        #Function to update account balance in file and database
        try:
            with open(account_file_path, "r") as file:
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
                account_change.append(f'{self.username},{self.password},{self.balance}\n')
            else:
                account_change.append(line)
        try:
            with open(account_file_path, "w") as file:
                file.writelines(account_change)
        except FileNotFoundError:
            print("account.txt file not found")

        connection = sqlite3.connect("crypto.db")
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE Accounts SET balance = ? WHERE username = ?",
            (self.balance, self.username)

        )
        connection.commit()
        print("Balance update in account table")
        connection.close(

        )



    @staticmethod
    def create_account(username, password, initial_deposit):
        #Function to create new account with an initial deposit

        account = Account(username, password, initial_deposit)
        portfolio = Portfolio(username)
        with open(account_file_path,"a") as file:
            file.writelines(f'{username},{password},{initial_deposit:.2f}\n')
            print(f'{username} account created. Your current balance is {initial_deposit:.2f}')

            connection = sqlite3.connect("crypto.db")
            cursor = connection.cursor()

            cursor.execute("""
            INSERT INTO Accounts (username, password, balance)
            VALUES (?, ?, ?)
            """, (username, password, initial_deposit))

            connection.commit()
            cursor.close()
            connection.close()

            return account, portfolio



    @staticmethod
    def login(username, password):
        #Function to log in and account with username and password match

        with open(account_file_path,"r") as file:
            accounts = file.readlines()
        for account in accounts:
            user, passwrd, balance = [field.strip() for field in account.split(",")]
            if user == username and passwrd == password:
                print("You have successfully log in. ")
                return Account(username, password, float(balance)), Portfolio(username)
        print("Invalid username or password.")

#Asset price dictionary
assets = {
    "Bitcoin": 0,
    "Ethereum": 0,
    "Gold": 0,
    "Silver": 0
}

def fetch_crypto_prices():
#Function to get live crypto price
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": "bitcoin,ethereum",
        "vs_currencies": "usd"
    }
    try:
        response_from_web = requests.get(url, params=params)
        if response_from_web.status_code == 200:
            data_receive = response_from_web.json()
            assets['Bitcoin'] = data_receive.get('bitcoin', {}).get('usd', 0)
            assets['Ethereum'] = data_receive.get('ethereum', {}).get('usd', 0)
            print("Cryptocurrency prices updated:")
            print(f"BTC: {assets['Bitcoin']} USD, Ethereum: {assets['Ethereum']} USD")
        else:
            print(f"Fetching of crypto price failed.{response_from_web.status_code}")
            print("Response >", response_from_web.text)
    except Exception as e:
        print("Error when fetching crypto prices", e)

def fetch_forex_prices():
#Function to get live gold and silver prices

    try:
        # Fetch Gold Price
        gold_url = "https://forex-data-feed.swissquote.com/public-quotes/bboquotes/instrument/XAU/USD"
        gold_response_web = requests.get(gold_url)
        if gold_response_web.status_code == 200:
            gold_data_receive = gold_response_web.json()
            print("Gold Response :", gold_data_receive)
            for data in gold_data_receive:
                for profile in data.get('spreadProfilePrices', []):
                    if profile.get('spreadProfile', '').lower() == 'standard':
                        assets['Gold'] = profile.get('bid', 0)
                        break
                if assets['Gold']:
                    break
            print(f"Gold price updated: {assets['Gold']} USD")
        else:
            print(f"Fetching of gold price failed.{gold_response_web.status_code}")
            print("Response:", gold_response_web.text)

        # Fetch Silver Price
        silver_url = "https://forex-data-feed.swissquote.com/public-quotes/bboquotes/instrument/XAG/USD"
        silver_response_web = requests.get(silver_url)
        if silver_response_web.status_code == 200:
            silver_data = silver_response_web.json()
            print("Silver Response :", silver_data)
            for data in silver_data:
                for profile in data.get('spreadProfilePrices', []):
                    if profile.get('spreadProfile', '').lower() == 'standard':
                        assets['Silver'] = profile.get('bid', 0)
                        break
                if assets['Silver']:
                    break
            print(f"Silver price updated: {assets['Silver']} USD")
        else:
            print(f"Fetching of silver price failed.{silver_response_web.status_code}")
            print("Response:", silver_response_web.text)

    except Exception as e:
        print("Error fetching prices from Forex API:", e)



def update_asset_prices():
#Function that update all asset prices

    fetch_crypto_prices()
    fetch_forex_prices()
    print("\nUpdated Asset Prices:")
    for asset, price in assets.items():
        print(f"{asset}: {price} USD")



class Asset:
    def __init__(self, name, quantity):
        self.name = name
        self.price = assets.get(name, 0)
        self.quantity = quantity

    def get_value(self):
        #Function that calculate asset total value
      return self.quantity * self.price


class Portfolio:
    def __init__(self, username):
        self.username = username
        self.dictionary = {}
        self.connection = sqlite3.connect('crypto.db')
        self.cursor = self.connection.cursor()


    def add_asset(self, asset_name, quantity):
        #Function is used to add asset to the portfolio

        self.cursor.execute("SELECT quantity FROM Portfolio WHERE username = ? AND asset_name = ?", (self.username, asset_name))
        result = self.cursor.fetchone()

        if result is None:
            self.cursor.execute("INSERT INTO Portfolio (username, asset_name, quantity) VALUES (?, ?, ?)",(self.username, asset_name, quantity))
        else:
            present_quantity = result[0]
            update_quantity = present_quantity + quantity
            self.cursor.execute("UPDATE Portfolio SET quantity = ? WHERE username = ? AND asset_name = ?",(update_quantity, self.username, asset_name))

            self.connection.commit()
            print(f'{quantity} of {asset_name} added to {self.username} portfolio.')


    def remove_asset(self, asset_name, quantity):
        #Function is used to remove asset to the portfolio
        self.cursor.execute("SELECT quantity FROM Portfolio WHERE username = ? AND asset_name = ?",(self.username, asset_name))
        result = self.cursor.fetchone()
        if result is None or result[0] < quantity:
            print(f"Insufficient quantity of {asset_name}")
            return False

        updated_quantity = result[0] - quantity
        if updated_quantity == 0:
            self.cursor.execute("DELETE FROM Portfolio WHERE username = ? AND asset_name = ?",(self.username, asset_name))
        else:
            self.cursor.execute("UPDATE Portfolio SET quantity = ? WHERE username = ? AND asset_name = ?",(updated_quantity, self.username, asset_name))

        self.connection.commit()
        print(f'{quantity} of { asset_name} removed from {self.username} portfolio')
        return True


    def view_holding(self):
        #Function used to view portfolio holding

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

    @staticmethod
    def buy_asset(self, account, asset_name, quantity):
        #Function to buy asset and update balance

        if asset_name not in assets:
            print("Asset not available for purchase.")
            return

        total_cost = assets[asset_name] * quantity
        if account.balance >= total_cost:
            account.withdraw(total_cost)
            self.add_asset(asset_name, quantity)
            account.update_balance()
            self.save_transaction(account.username, asset_name, quantity, "Buy")
    @staticmethod
    def sell_asset(self, account, asset_name, quantity):
        #Function to sell asset and update balance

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
        #Function to save transaction to database and file

        with open(transaction_file_path, "a") as file:
            transaction_time = datetime.datetime.now()
            file.writelines(f'{action}: {asset} {quantity} for {username} at {transaction_time}')
            print(f'Transaction save: {action} {quantity} of {asset} for {username}')

        with sqlite3.connect("crypto.db") as connection:
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO Transactions (username, asset_name, quantity, action, date)
                VALUES (?, ?, ?, ?, ?)
            """,(username, asset, quantity, action, transaction_time))
            connection.commit()
            print(f'Transaction saved to database: {username}, {quantity}, {asset}, {action}, {transaction_time} ')

    @staticmethod
    def view_assets(assets):
        #Function to display prices of all asset

        response = f'{"Assets":<10} | {"Price":>10}\n'
        for asset, price in assets.items():
            response += f'{asset:<10} : {price:>10}\n'
        return response







if __name__ == '__main__':


    update_asset_prices()