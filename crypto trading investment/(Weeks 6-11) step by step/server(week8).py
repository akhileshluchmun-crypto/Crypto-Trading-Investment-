from socket import *
from oop import *

HOST = 'localhost' # or  '127.0. 0.1'
PORT = 50078
BUFSIZE = 1024

ADDRESS = (HOST, PORT)
# 1 socket
server_socket = socket(AF_INET, SOCK_STREAM)
# 2 bind
server_socket.bind(ADDRESS)
# 3 listen
server_socket.listen(5)

accounts_dict = {}
account_path= "/Users/yudhishluchmun/Desktop/crypto/crypto file/accounts.txt"

def load_accounts():
    global accounts_dict
    with open(account_path, "r") as file:
        accounts = file.readlines()
        for account in accounts:
            user, password, balance = account.strip().split(",")
            accounts_dict[user] = {
                'password': password,
                'balance': float(balance)
            }
    return  accounts_dict

def load_portfolios():
    with open("/Users/yudhishluchmun/Desktop/crypto/crypto file/portfolio.txt", "r") as file:
        portfolios = file.readlines()




    return portfolios

def update_account_balance(username, amount, action):

    with open(account_path, "r") as file:
        to_update_accounts = file.readlines()

        for line in to_update_accounts:
            acc_username, acc_password, acc_balance = line.strip().split(",")
            if acc_username == username:
                acc_found = Account(acc_username, acc_password, float(acc_balance))
                break

        if action == "withdraw":
            acc_found.withdraw(amount)
        elif action == "deposit":
            acc_found.deposit(amount)
        else:
            return "Invalid action"

        acc_found.update_balance()
        return f"{action} of {amount}. New balance: {acc_found.balance:.2f}"

def process_trade(username, asset, quantity, action):

    account_info = accounts_dict[username]
    trade_account = Account(username,account_info['password'],account_info['balance'])
    trade_portfolio = Portfolio(username)

    if action == 'buy':
        total_cost = assets[asset] * quantity
        if trade_account.balance >= total_cost:
            trade_portfolio.buy_asset(account, asset, quantity)
            return f'{username} bought {quantity}{asset}'

    elif action == 'sell':
        asset_object = portfolio.dictionary[asset]
        if asset_object.quantity >= quantity:
            portfolio.sell_asset(account, asset, quantity)
            return f'{username} sold {quantity}{asset}'

    else:
        print("Invalid action")


assets = {
    "Bitcoin": 5000,
    "Ethereum": 3000,
    "Gold": 1800,
    "Silver": 25
}


load_accounts()

while True:
    print('Waiting for connection ...')
    # 4. accept
    client_socket, address = server_socket.accept()
    print(f'... connection from : {address}')
    client_socket.send(b'Hello i am server.')

    while True:
        message = client_socket.recv(BUFSIZE)
        print(message)
        if not message:
            print('Client disconnected')
            break

        message = message.decode()
        print(message)
        if message == "Load account":
            accounts = load_accounts()
            print("Running load account")
            client_socket.send(str(accounts).encode())
        elif message == "Display account":

            username = client_socket.recv(BUFSIZE).decode()
            if username in accounts_dict:
                balance = accounts_dict[username]["balance"]
                response = f'Your balance is: {balance:.2f}'
                client_socket.send(response.encode())
            else:
                response = 'Account not found.'
                client_socket.send(response.encode())
        elif message == "view asset":

            response = Portfolio.view_assets(assets)
            print(f"Response before sending:{response}")
            client_socket.sendall(response.encode())

        elif message == "Update Balance":
            transaction_data = client_socket.recv(BUFSIZE).decode()
            transaction = eval(transaction_data)
            username = transaction[0]
            action = transaction[1]
            amount = transaction[2]
            response = update_account_balance(username, amount, action)
            client_socket.send(response.encode())
        elif message == "Trade":
            trade_data = client_socket.recv(BUFSIZE).decode()
            trade = eval(trade_data)
            username = trade[0]
            asset = trade[2]
            quantity = trade[3]
            action = trade[1]
            response = process_trade(username, asset, quantity, action)
            if response:
                client_socket.send(response.encode())
            else:
                client_socket.send(b"Error processing trade")


        else:
            print("Invalid command received")




    client_socket.close()