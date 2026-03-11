from socket import *




HOST = 'localhost'
PORT = 50078
BUFSIZE = 1024
ADDRESS = (HOST, PORT)
# 1 socket
client_socket = socket(AF_INET, SOCK_STREAM)
# 2 connect
client_socket.connect(ADDRESS)
# 3. receive
print(client_socket.recv(BUFSIZE).decode())


def display_account():

    username = input("Enter username: ")
    client_socket.send(username.encode())
    response = client_socket.recv(BUFSIZE).decode()
    print(response)

def view_assets():
    response = client_socket.recv(BUFSIZE).decode()
    print("Assets :")
    print(response)

def add_funds(amount):

    action = "deposit"
    transaction = [username, action, amount]
    transaction_encode = str(transaction).encode()
    client_socket.send(transaction_encode)

def withdraw_funds(amount):

    action = "withdraw"
    transaction = [username, action, amount]
    transaction_encode = str(transaction).encode()
    client_socket.send(transaction_encode)

def execute_trade(username,asset, quantity, action):
    trading = [username, action, asset, quantity]
    trading_encode = str(trading).encode()
    client_socket.send(trading_encode)


def sign_up():



    for _ in range(3):
        prompt = client_socket.recv(BUFSIZE).decode()
        print(prompt)
        user_input = input("> ")
        client_socket.send(user_input.encode())

    response = client_socket.recv(BUFSIZE).decode()
    print(response)


while True:

    print("1. Load account")
    print("2. Display account")
    print("3. View asset ")
    print("4. Update Balance")
    print("5. Trade")
    print("6. Sign up")
    choice = input('Enter choice > ').strip()

    if not choice:

        break

    client_socket.send(choice.encode())

    if choice == "Load account":
        reply = client_socket.recv(BUFSIZE).decode()
        print(f' account: {reply}')

    elif choice == "Display account":
        display_account()

    elif choice == "view asset":
        view_assets()

    elif choice == "Update Balance":
        username = input("Enter username: ")
        action = input("Enter action (deposit/withdraw): ")
        amount = float(input("Enter amount: "))

        if action == "deposit":
            add_funds(amount)
        elif action == "withdraw":
            withdraw_funds(amount)
        else:
            print("Invalid action. Try again")

        response = client_socket.recv(BUFSIZE).decode()
        print(response)

    elif choice == "Trade":
        username = input("Enter username: ")
        action = input("Enter action (buy/sell): ")
        asset = input("Enter asset name: ")
        quantity = float(input("Enter quantity: "))
        execute_trade(username,asset, quantity, action)
        response = client_socket.recv(BUFSIZE).decode()
        print(response)

    elif choice == "Sign up":
        sign_up()

    else:
        print("Invalid command. Try again")



client_socket.close()

