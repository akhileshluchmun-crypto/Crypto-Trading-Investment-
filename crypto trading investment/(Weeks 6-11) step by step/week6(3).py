
assets = {
    "Bitcoin": 5000,
    "Ethereum": 3000,
    "Gold": 1800,
    "Silver": 25
}

portfolio = {}

def view_assets():
    print(f'{"Assets":<10} | {"Price":>10}')
    for asset, price in assets.items():
        print(f'{asset:<10} : {price:>10}')

def read_account(path):
    with open(path, "r") as file:
        return file.readlines()

def write_account(path, account_change):
    with open(path, "w") as file:
        file.writelines(account_change)


def buy_asset(username, asset, quantity):

    if asset not in assets:
        print("Asset not found.")
        return

    total_cost = quantity * assets[asset]

    account_change = []
    search_user = False
    user_balance = 0.0

    account = read_account("/Users/yudhishluchmun/Desktop/accounts.txt")
    for line in account:
        acc_detail = line.strip().split(",")
        if acc_detail[0] == username:
            search_user = True
            user_balance = float(acc_detail[2])

            if user_balance < total_cost:
                print("Insufficient funds for transaction.")
                return
            else:
                user_balance -= total_cost
                account_changed = f'{acc_detail[0]}, {acc_detail[1]}, {user_balance:.2f}\n'
                account_change.append(account_changed)
        else:
            account_changed = line
            account_change.append(account_changed)

    if not search_user:
        print("Username not found.")
        return


    write_account("/Users/yudhishluchmun/Desktop/accounts.txt",account_change)

    if username not in portfolio:
        portfolio[username] = {}
    else:
        pass
    if asset not in portfolio[username]:
        portfolio[username][asset] = quantity
    else:
        portfolio[username][asset] += quantity


    print(f'Purchase successful! {username} bought {quantity:.3f} of {asset} for ${total_cost:.2f}. New balance: ${user_balance:.2f}')
    print(f'Updated portfolio: {portfolio[username]}')

def sell_asset(username, asset, quantity):
    if username not in portfolio:
        print(f'user {username} not found in portfolio')

    if asset not in portfolio[username]:
        print("Asset not found in portfolio.")
        return

    if portfolio[username][asset] < quantity:
        print("Insufficient quantity.")
        return

    account_change = []
    user_balance = 0.0
    total_sell = quantity * assets[asset]

    account = read_account("/Users/yudhishluchmun/Desktop/accounts.txt")
    for line in account:
        acc_detail = line.strip().split(",")
        if acc_detail[0] == username:
            user_balance = float(acc_detail[2]) + total_sell
            account_changed = f'{acc_detail[0]}, {acc_detail[1]}, {user_balance:.2f}\n'
        else:
            account_changed = line
        account_change.append(account_changed)

    write_account("/Users/yudhishluchmun/Desktop/accounts.txt",account_change)

    portfolio[username][asset] -= quantity
    if portfolio[username][asset] == 0:
        del portfolio[username][asset]

    print(f'{asset} successfully sold! Total {quantity} of {asset} is {total_sell:.2f}. New balance: ${user_balance:.2f}')

def view_portfolio(username):
    print(f'{username} Portfolio')
    print(f'{"Asset":<10} | {"Quantity":<10} | {"Value":<10}')

    portfolio_balance = 0
    for asset, quantity in portfolio[username].items():
        asset_price = quantity * assets[asset]
        portfolio_balance += asset_price
        print(f'{asset:<10} | {quantity:<10} | {asset_price:<10}')
    print(f'Total Portfolio Value : {portfolio_balance} ')

import  datetime
def save_transaction(username, asset, quantity, action):
    date = datetime.datetime.now()

    if action not in ["buy","sell"]:
        print("Invalid action")
        return
    transaction = f'{username}, {asset}, {quantity}, {action}, {date}'
    try:
        with open("/Users/yudhishluchmun/Desktop/transactions.txt","a") as file:
            file.writelines(transaction)
        print(f'Transaction saved:{transaction}')
    except FileNotFoundError:
        print("File not found")




if __name__ == '__main__':
    buy_asset("Yudhish","Bitcoin",5)
    buy_asset("Yudhish", "Silver", 10000)
    buy_asset("Yudhish", "Gold", 50000)
    sell_asset("Yudhish", "Bitcoin",2)
    view_portfolio("Yudhish")
    save_transaction("Yudhish", "Bitcoin", 3,"buy")