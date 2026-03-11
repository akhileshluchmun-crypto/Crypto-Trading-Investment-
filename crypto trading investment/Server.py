
from socket import *
from oop import *
from datetime import datetime
import sqlite3


HOST = 'localhost' # or  '127.0. 0.1'
PORT = 50079
BUFSIZE = 1024

ADDRESS = (HOST, PORT)
# 1 socket
server_socket = socket(AF_INET, SOCK_STREAM)
# 2 bind
server_socket.bind(ADDRESS)
# 3 listen
server_socket.listen(5)

accounts_dict = {}
script_direction = os.path.dirname(__file__)
account_file_path = os.path.join(script_direction, "crypto_file", "accounts.txt")
portfolio_file_path = os.path.join(script_direction, "crypto_file", "portfolio.txt")
os.makedirs(os.path.dirname(account_file_path), exist_ok=True)


# Establish a connection to SQLite and create a database file named 'crypto.db'
conn = sqlite3.connect('crypto.db')

# Create a cursor object to execute SQL commands
cursor = conn.cursor()

# Create the user detail table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Accounts (
    ID INTEGER PRIMARY KEY AUTOINCREMENT,  
    username TEXT NOT NULL UNIQUE,         
    password TEXT NOT NULL,                
    balance REAL NOT NULL DEFAULT 0.0      
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Portfolio (
    ID INTEGER PRIMARY KEY AUTOINCREMENT,  
    username TEXT NOT NULL,                
    asset_name TEXT NOT NULL,              
    quantity REAL NOT NULL,                
    FOREIGN KEY (username) REFERENCES Accounts (username),
    UNIQUE (username, asset_name)          
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS Transactions(
    ID INTEGER PRIMARY KEY AUTOINCREMENT,       
    username TEXT NOT NULL,                     
    asset_name TEXT NOT NULL,                   
    quantity REAL NOT NULL,                     
    action TEXT NOT NULL,                       
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,   
    FOREIGN KEY (username) REFERENCES Accounts (username)

);
""")


# Commit changes and close the connection
conn.commit()
cursor.close()
conn.close()

print("Database and user data table created successfully.")


def login(username, password):
    """
    Function take username and password and check if it matches an account in the database
    """
    with sqlite3.connect("crypto.db") as conn:
        cursor = conn.cursor()
        #Check for username and password similar in pair
        cursor.execute("SELECT username, password FROM Accounts WHERE username = ? AND password = ?",(username, password))
        account = cursor.fetchone()
        print(f'{account}')
        return account is not None



def view_portfolio(username):
    """
    Look for user portfolio in the database
    """
    with sqlite3.connect("crypto.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""SELECT asset_name, quantity FROM Portfolio WHERE username = ?""",(username,))
        display_portfolio_data = cursor.fetchall()

        if display_portfolio_data:
            #Display portfolio format
            data = "Asset\t\tQuantity\n"
            data += "\n".join(f'{row[0]}\t\t{row[1]}' for row in display_portfolio_data)
            return data
        else:
            return "No portfolio found"

def view_transaction(username):
    """
    Look for user transaction in the database
    """
    with sqlite3.connect("crypto.db") as conn:
        cursor = conn.cursor()
        #Transaction is displayed in descending order of date
        cursor.execute("""SELECT date, asset_name, quantity, action FROM Transactions Where username = ? ORDER BY date DESC""", (username,))
        transactions = cursor.fetchall()
    if transactions:
        data = "Date\t\tAsset\t\tQuantity\tAction\n"
        data += "\n".join(
            f'{date_format_transaction(row[0])}\t{row[1]}\t{row[2]}\t{row[3]}' for row in transactions
        )
        return data
    else:
        return 'No transaction found'

def date_format_transaction(data_str):
    display = datetime.strptime(data_str,'%Y-%m-%d %H:%M:%S.%f' )

    return display.strftime('%Y-%m-%d %H:%M:%S')

def load_account_from_db(username):
    """
    account detail is loaded from the database
    """
    connection = sqlite3.connect("crypto.db")
    cursor = connection.cursor()
    cursor.execute("SELECT username, password, balance FROM Accounts WHERE username = ?", (username,))
    account = cursor.fetchone()
    connection.close()

    if account:
        return {
            "username": account[0],
            "password": account[1],
            "balance": account[2]
        }
    else:
        return None


def execute_trade(username, asset, quantity, action):
    """
    Sell or Buy action is executed to user account
    """

    if action == "buy":
        buy_asset(username, asset, quantity)
        return f"{quantity} of {asset} bought by {username}"
    elif action == "sell":
        sell_asset(username, asset, quantity)
        return f"{quantity} of {asset} sold by {username}"
    else:
         return "Invalid action."



def update_balance_in_db(username, amount, action):
    """
    User balance is either deposit or withdraw from account
    """

    account_data_db = load_account_from_db(username)
    if not account_data_db:
        return "Account not found"
    #Account object is created by using import oop.py to use its methods
    user = Account(
        username = account_data_db["username"],
        password = account_data_db["password"],
        balance = float(account_data_db["balance"])
    )

    if action == "withdraw":
        user.withdraw(amount)
    elif action == "deposit":
        user.deposit(amount)
    else:
        return "Invalid action."
    #Database is updated with new balance
    user.update_balance()
    return f'{amount:.2f} has been {action}. New balance: {user.balance:.2f}'


def update_portfolio_in_db(username, asset, quantity, action):
    """
    User portfolio is updated from buying or selling assets
    """

    if quantity <= 0:
        print("Please enter valid quantity")
        return
    connection = sqlite3.connect("crypto.db")
    cursor = connection.cursor()
    try:
        with connection:
            cursor = connection.cursor()
            #Quantity of asset is checked un user portfolio
            cursor.execute("SELECT quantity FROM Portfolio WHERE username = ? AND asset_name = ?",(username, asset))
            data = cursor.fetchone()
            connection.commit()
            if action == "buy":
                #New record is added if not existed
                if data is None:
                    cursor.execute(
                        """INSERT INTO Portfolio (username, asset_name, quantity) VALUES (?, ?, ?)""",(username, asset, quantity))
                    print(f"{quantity} of {asset} added to {username}'s portfolio.")
                else:
                    #If already exist asset, quantity is increased
                    cursor.execute(
                        """UPDATE Portfolio SET quantity = quantity + ? WHERE username = ? AND asset_name = ?""",(quantity, username, asset))
                    print(f"{quantity} of {asset} added to {username}'s portfolio.")

            elif action == "sell":
                #If asset is none or not enough quantity, selling is denied
                if data is None or data[0] < quantity:
                    print("No asset found to sell or insufficient quantity.")
                    return
                elif data[0] == quantity:
                    # if all asset are sold, record is deleted from database
                    cursor.execute(
                        """DELETE FROM Portfolio WHERE username = ? AND asset_name = ?""",(username, asset))
                else:
                    #Quantity is reduced from existing asset
                    cursor.execute("""UPDATE Portfolio SET quantity = quantity - ? WHERE username = ? AND asset_name = ?""",(quantity, username, asset))
                    print(f"{quantity} of {asset} removed from {username}'s portfolio.")
            else:
                print("Invalid action.")
                return
            cursor.execute("SELECT asset_name, quantity FROM Portfolio WHERE username = ?", (username,))
            portfolio = cursor.fetchall()


            with open(portfolio_file_path, "w") as file:
                for asset_name, qty in portfolio:
                    file.write(f"{username},{asset_name},{qty}\n")

    finally:
            connection.commit()
            cursor.close()
            connection.close()




def sell_asset( username, asset, quantity):
    """
    Function is used to sell quantity of asset and update portfolio, balance, transaction
    """
    #Check if asset exist for trade
    if asset not in assets:
        print("This asset is not available for trade.")
        return

    #Current price of asset is determined
    price = assets[asset]
    total_revenue = quantity * price

    with sqlite3.connect("crypto.db") as connection:
        cursor = connection.cursor()

        #Check if quantity of asset to sell is available
        cursor.execute("SELECT quantity FROM Portfolio WHERE username = ? AND asset_name = ?",(username, asset) )
        connection.commit()
        data = cursor.fetchone()
        print(data)
        if not data or data[0] < quantity:
            print("Insufficient amount.")
            return
        #User balance is updated from revenue of sale
        cursor.execute("UPDATE Accounts SET balance = balance + ? WHERE username = ?",(total_revenue, username))
        connection.commit()
        update_portfolio_in_db(username,asset,quantity,"sell")
        #Transaction is also updated
        Portfolio.save_transaction(username, asset, quantity, "sell")
        connection.commit()
        print(f"{quantity} of {asset} was sold for {total_revenue:.2f}.")
    return  f"Successfully sold {quantity} of {asset} for {total_revenue:.2f}"





def buy_asset( username, asset, quantity):
    """
    Function is used to quantity of asset and update portfolio, balance, transaction
    """

    if asset not in assets:
        print("Asset not available for purchase.")
        return
    #Cost of quantity of assets is calculated
    price = assets[asset]
    total_cost = quantity * price

    with sqlite3.connect("crypto.db") as connection:
        cursor = connection.cursor()
        #Check user current balance
        cursor.execute("SELECT balance FROM Accounts WHERE username = ?",(username,))
        data = cursor.fetchone()
        connection.commit()
        print(data)
        if not data:
            print("User not found")
            return

        current_balance = data[0]
        #Check if balance has enough fund for purchase
        if current_balance < total_cost:
            return "Insufficient balance for transaction."
        #User balance is also deducted of amount
        cursor.execute("UPDATE Accounts SET balance = balance - ? WHERE username = ?",(total_cost, username))
        connection.commit()
        update_portfolio_in_db( username, asset, quantity, "buy")
        #Transaction is updated and recorded
        Portfolio.save_transaction(username, asset, quantity, "buy")

    connection.commit()
    print(f"{quantity} of {asset} bought for {total_cost:.2f}")
    return F'Successfully bought {quantity} of {asset} for {total_cost:.2f}.'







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
        if message == "Login":
            client_socket.send(b"Enter username:")
            username = client_socket.recv(BUFSIZE).decode()
            print(username)

            client_socket.send(b"Enter password:")
            password = client_socket.recv(BUFSIZE).decode()
            print(password)

            if login(username, password):
                client_socket.send(b'Login successful')
            else:
                client_socket.send(b'Invalid username or password')

        elif message == "Sign up":
            client_socket.send(b'Enter username:')
            username = client_socket.recv(BUFSIZE).decode()

            client_socket.send(b'Enter password:')
            password = client_socket.recv(BUFSIZE).decode()


            client_socket.send(b'Enter initial deposit:')
            initial_deposit = float(client_socket.recv(BUFSIZE).decode())

            account, portfolio = Account.create_account(username, password, initial_deposit)

            if account:
                response =f'Account created for {username}. Initial balance: {initial_deposit:.2f}'
            else:
                response = f'Error. Failed to create account for {username}'

            client_socket.send(response.encode())


        elif message.startswith("Display account") :

            username = message.split(":")[1]
            print(username)
            account = load_account_from_db(username)
            if account:
                response = f"Your balance is: {account['balance']:.2f}"
            else:
                response = 'Account not found.'

            client_socket.send(response.encode())


        elif message == "view asset":
            update_asset_prices()
            response = Portfolio.view_assets(assets)
            print(f"Response before sending: {response}")
            client_socket.sendall(response.encode())

        elif message == "Update Balance":
            client_socket.send(b'Ready for balance update')  # Confirm readiness to the client
            transaction_data = client_socket.recv(BUFSIZE).decode()

            try:

                username, action, amount_str = transaction_data.split(":")
                amount = float(amount_str)
                response = update_balance_in_db(username, amount, action)
                client_socket.send(response.encode())
            except ValueError:
                client_socket.send(b"Invalid transaction data received")
            except Exception as e:
                client_socket.send(f"Error processing transaction: {e}".encode())


        elif message == "Trade":
            client_socket.send(b"Ready for trade data")

            trade_data = client_socket.recv(BUFSIZE).decode()
            trade = eval(trade_data)
            username = trade[0]
            action = trade[1]
            asset = trade[2]
            quantity = float(trade[3])
            try:
                execute_trade(username, asset, quantity, action)
                response = f"Transaction was successful: {action} {quantity} of {asset}"
            except Exception as e:
                response = f'Transaction failed: {str(e)}'

            client_socket.send(response.encode())
            print(response)


        elif message == "View Transaction":
            client_socket.send(b'Ready for transaction')

            username = client_socket.recv(BUFSIZE).decode()
            response = view_transaction(username)

            client_socket.send(response.encode())

        elif message == "Load Portfolio":

            client_socket.send(b'Ready for portfolio')
            username = client_socket.recv(BUFSIZE).decode()

            response = view_portfolio(username)
            client_socket.send(response.encode())


        else:
            print("Invalid command received")




    client_socket.close()


