
from socket import *
import tkinter
from tkinter import messagebox
from tkinter import PhotoImage
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import requests
import pandas as pd
from matplotlib.figure import Figure




HOST = 'localhost'
PORT = 50079
BUFSIZE = 1024
ADDRESS = (HOST, PORT)
# Client socket is created to communicate with server
client_socket = socket(AF_INET, SOCK_STREAM)
# Connection to server is established at the specific address
client_socket.connect(ADDRESS)
# Print "Hello i am server" message is received from server
print(client_socket.recv(BUFSIZE).decode())



def fetch_last_month_crypto_data(crypto):
    """
    This function fetches crypto price from last month(30 days) from the CoinGecko API.
    """
   #Api endpoint and query parameters is define
    api_url = "https://api.coingecko.com/api/v3/coins/{}/market_chart".format(crypto)
    query_parameters = {"vs_currency": "usd", "days": "30"}

   #Get request that the API send
    response = requests.get(api_url, params=query_parameters)
    if response.status_code == 200:
        data_retrieve = response.json()
        prices = data_retrieve["prices"]  # List of [timestamp, price]

        # CoinGecko API returns data in a nested list format
        data = pd.DataFrame(prices, columns=["Timestamp", "Price"])

        #Timestamp is converted from milliseconds to datetime format
        data["Timestamp"] = pd.to_datetime(data["Timestamp"], unit="ms")
        return data
    else:
        raise Exception(f"Failed to fetch {crypto} data: {response.status_code}, {response.text}")



username_when_login = None

class CryptoTrading(tkinter.Tk):
    """
    This is the main class of the crypto trading platform. Which will handle the initialization and navigation between frames.
    """
    def __init__(self):
        super().__init__()
        self.title("CRYPTO")
        self.geometry("1450x1000")
        self.configure(bg="#000000")

        # All pages of the application is initialized and store them in a dictionary
        #Login, Signup, MainPage, UpdateBalance. Each page is a separate frame
        self.frames = {
            LoginPage: LoginPage(self),
            SignupPage: SignupPage(self),
            MainPage: MainPage(self),
            UpdateBalancePage: UpdateBalancePage(self)
        }

        # All frames are added to the frid layout
        for frame in self.frames.values():
            frame.grid(row=0 , column=0, sticky="nsew")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Login page is shown by default
        self.open_frame(LoginPage)

    def open_frame(self, container):
        """
        The required frame is displayed by bringing it to the front
        """
        frame = self.frames[container]
        # The frame is displayed
        frame.tkraise()

# Login page class
class LoginPage(tkinter.Frame):
    """
    Login page GUI which allow user to log in tot the application
    """
    def __init__(self, parent):
        super().__init__(parent, bg="#000000")

        #Background image is loaded and displayed
        self.bg_image = PhotoImage(file="backgroundpic.png")
        self.canvas = tkinter.Canvas(self, width=500, height=400)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_image(0,0, image=self.bg_image, anchor="nw")

        #Create container for the login form
        container = tkinter.Frame(self, bg="#000000", width=500, height=500)
        container.place(relx=0.5, rely=0.5, anchor="center")

        #Labels , entries and buttons are added
        tkinter.Label(container, text="CRYPTO TRADING INVESTMENT", bg='#000000', fg='#FFFFFF', font=("Arial", 24, "bold")).pack(pady=20)
        tkinter.Label(container, text="Username", bg='#000000', fg='#FFFFFF', font=("Arial",14)).pack(pady=10)
        self.username_entry = tkinter.Entry(container, font=("Arial", 14), width=30)
        self.username_entry.pack(pady=5)

        tkinter.Label(container, text="Password", bg='#000000', fg='#FFFFFF', font=("Arial",14)).pack(pady=10)
        self.password_entry = tkinter.Entry(container, show="*", font=("Arial", 14), width=30)
        self.password_entry.pack(pady=5)

        tkinter.Button(container, text="Log in", command=self.login_action, bg="#FFFFFF",font=("Arial",14), width=20).pack(pady=20)
        tkinter.Button(container, text="Create new account", command=lambda: parent.open_frame(SignupPage), bg="#FFFFFF", font=("Arial", 14), width=20).pack(pady=10)




    def login_action(self):
        """
         Function is used to send data to the server and verify the response for login.
        """
        global username_when_login
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        # client send Login to the server
        client_socket.send(b"Login")
        response = client_socket.recv(BUFSIZE).decode()
        print(f'{response}')
        if response == "Enter username:":
            client_socket.send(username.encode())
        else:
            messagebox.showerror("Error from server username")
            return
        print(f'{username}')

        # Verify password
        response = client_socket.recv(BUFSIZE).decode()
        print(f'{response}')
        if response == "Enter password:":
            client_socket.send(password.encode())
        else:
            messagebox.showerror("Error from server password")
            return

        print(f'{password}')
        #Last response from server
        response = client_socket.recv(BUFSIZE).decode()
        print(f'{response}')
        if response == "Login successful":
            messagebox.showinfo("Success", "Login successful.")
            username_when_login = username
            self.master.open_frame(MainPage)

        else:
            messagebox.showerror("Error", "Login failed")

class SignupPage(tkinter.Frame):
    """
    This is the Signup page GUI where user can create new account.
    """
    def __init__(self, parent):
        super().__init__(parent, bg="#4A0E4E")

        #To load and display the background image for signup page
        self.bg_image = PhotoImage(file="signup.png")
        self.canvas = tkinter.Canvas(self, width=800, height=600)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_image(0, 0, image=self.bg_image, anchor="nw") # Display the image on the Canvas

        #Container for Signup frame is created
        self.container = tkinter.Frame(self, bg="#FFFFFF", width=500, height=600)
        self.container.place(relx=0.5, rely=0.5, anchor="center")

        #Title label (Sign up) is added
        tkinter.Label(self.container, text="Sign UP", bg='#FFFFFF', fg='#000000', font=('Arial', 24, "bold")).pack(pady=20)

        #Space to enter username
        tkinter.Label(self.container, text="Username",bg="#FFFFFF", fg='#000000', font=("Arial", 14), width=40).pack(pady=14)
        self.username_entry = tkinter.Entry(self.container, font=("Arial",14), width=30)
        self.username_entry.pack(pady=5)

        #Space to enter password
        tkinter.Label(self.container, text="Password", bg='#FFFFFF', fg='#000000', font=("Arial", 14)).pack(pady=10)
        self.password_entry = tkinter.Entry(self.container, show='*', font=("Arial", 14), width=30)
        self.password_entry.pack(pady=5)

        #Space to enter initial deposit
        tkinter.Label(self.container, text="Initial Deposit", bg='#FFFFFF', fg='#000000', font=("Arial", 14)).pack(pady=10)
        self.deposit_entry = tkinter.Entry(self.container, font=("Arial", 14), width=30)
        self.deposit_entry.pack(pady=5)

        #Creating an account and cancel button
        tkinter.Button(self.container, text="Create Account",command=self.signup_action, bg="#DAB1DA", fg='#000000', font=("Arial", 14),width=20).pack(pady=20)
        tkinter.Button(self.container, text="Cancel", command=lambda: parent.open_frame(LoginPage), bg="#FFFFFF", fg='#000000', font=("Arial", 14), width=20).pack(pady=10)

    def signup_action(self, parent=None):
        """
        Function send username, password and initial deposit to the server.
        user input is validated else return error message
        """
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        try:
            #initial deposit is converted to float datatype for validation
            initial_deposit = float(self.deposit_entry.get().strip())
        except ValueError:
            #Error message is displayed if number is invalid
            messagebox.showerror("Error, invalid amount")
            return
        #All fields are validated
        if not username or not password or initial_deposit <= 0:
            messagebox.showerror("Error , all field should be fill")
            return
        try:
            #Client send (Sign up) to server
            client_socket.send(b'Sign up')
            #Handle server response for username
            response = client_socket.recv(BUFSIZE).decode()
            if response == "Enter username:":
                client_socket.send(username.encode())
            else:
                messagebox.showerror("Error when working with username")
                return
            #Handle server response for password
            response =client_socket.recv(BUFSIZE).decode()
            if response == "Enter password:":
                client_socket.send(password.encode())
            else:
                messagebox.showerror("Error when working with password")
                return
            #Handle server response for initial deposit
            response = client_socket.recv(BUFSIZE).decode()
            if response == "Enter initial deposit:":
                client_socket.send(str(initial_deposit).encode())
            else:
                messagebox.showerror("Error when working with deposit")
                return
            #Last response from server
            last_response = client_socket.recv(BUFSIZE).decode()
            if "Account created" in last_response:
                messagebox.showinfo("Successfully created",last_response)
                parent.open_frame(LoginPage)
            else:
                messagebox.showerror("Error",last_response)
        except Exception as e:
            messagebox.showerror("Error except")

class MainPage(tkinter.Frame):
    """
    The main page allow user to view balance, portfolio details, transaction details, crypto graph, asset price and to trade crypto
    """
    def __init__(self, parent):
        super().__init__(parent, bg="#151324")

        #Main container for the page
        container = tkinter.Frame(self,bg="#151324")
        container.place(relx=0.5, rely=0.5, anchor="center")

        #Main page title which is at the top center
        tkinter.Label(self, text="CRYPTO TRADING PLATFORM", bg="#151324", fg="#FFFFFF", font=("Arial", 18)).pack(pady=10)

        #Right below the title the graph section is created and initialized
        self.create_graph()

        #Display of asset prices bottom center
        self.asset_price = tkinter.Label(self, text="", bg="#151324", fg="#ee53d8", font=("Arial",18))
        self.asset_price.pack(side="bottom", pady=20)
        #Function to update asset prices
        self.update_asset_prices()

        #Left section of the main page for view account, portfolio and transaction
        left_section = tkinter.Frame(self, bg="#3C1C3C")
        left_section.place(relx=0.05, rely=0.1, anchor="nw")

        #Container for portfolio
        portfolio_container = tkinter.Frame(self, bg="#3C1C3C")
        portfolio_container.pack(pady=20)

        #Display of account details
        self.account_detail = tkinter.Label(self, text="", bg="#151324", fg="#FFFFFF", font=("Arial", 18))
        self.account_detail.pack(pady=10, anchor="w")
        tkinter.Button(self, text="Display Account", command=self.display_account, bg="#FFFFFF", fg="#000000").pack(pady=10, anchor="w")

        #Space for portfolio display
        self.portfolio_display = tkinter.Text(self, bg="#000000", fg="#FFFFFF", wrap="word", width=40, height=15)
        self.portfolio_display.pack(pady=10, anchor="w", padx=10)
        tkinter.Button(self, text="Load Portfolio", command=self.load_portfolio, bg="#FFFFFF", fg="#000000").pack(pady=10, anchor="w")

        #Space for transaction display
        self.transaction_display = tkinter.Text(self, bg="#000000", fg="#FFFFFF", wrap="word", width=40, height=15)
        self.transaction_display.pack(pady=10, anchor="w", padx=10)
        tkinter.Button(self, text="Load Transactions", command=self.load_transactions, bg="#FFFFFF", fg="#000000").pack(pady=10, anchor="nw")

        #Right section of main page
        #Trade section
        trade_section = tkinter.Frame(self, bg="#151324")
        trade_section.place(relx=0.95, rely=0.1, anchor="ne")
        tkinter.Label(trade_section, text="Trade Section", bg="#151324", fg="#FFFFFF", font=("Arial",18)).pack(pady=(10, 20))

        #Selection of assets
        tkinter.Label(trade_section, text="Select Asset:", bg="#151324", fg="#FFFFFF").pack(pady=5)
        self.asset_var = tkinter.StringVar(value="Bitcoin")
        assets = {
            "Bitcoin": "bitcoin.png",
            "Ethereum": "ethereum.png",
            "Gold": "Gold.png",
            "Silver": "silver.png"
        }
        #Button to select asset
        asset_button_frame = tkinter.Frame(trade_section, bg="#151324")
        asset_button_frame.pack(pady=10)

        self.asset_images = {}

        for asset, image_path in assets.items():
            try:
                self.asset_images[asset] = PhotoImage(file=image_path)
                resized_image = self.asset_images[asset].subsample(2, 2)

                def on_enter(e):
                    e.widget['bg'] = "#151324"
                def on_leave(e):
                    e.widget['bg'] = "#151324"

                button = tkinter.Button(
                    asset_button_frame,
                    text=asset,
                    image=resized_image,
                    compound="top",
                    command=lambda a=asset: self.set_selected_asset(a),
                    bg="#151324",
                    fg="#FFFFFF",
                    width=70,
                    height=70
                )
                button.pack(pady=5)

                button.bind("<Enter>", on_enter)
                button.bind("<Leave>", on_leave)

                # Save resized image to prevent garbage collection
                self.asset_images[asset] = resized_image

            except Exception as e:
                print(f"Error loading image for {asset}: {e}")

        #Buy and Sell action button and quantity entry
        action_button_frame = tkinter.Frame(trade_section, bg="#151324")
        action_button_frame.pack(pady=10)

        self.action_var = tkinter.StringVar(value="Buy")
        #Radio button for buy and sell
        tkinter.Radiobutton(action_button_frame,text="Buy",variable=self.action_var,value="Buy",bg="#151324",fg="#FFFFFF").pack(side="left", padx=10)
        tkinter.Radiobutton(action_button_frame,text="Sell",variable=self.action_var,value="Sell" ,bg="#151324",fg="#FFFFFF").pack(side="left", padx=10)

        #Space for trade quantity
        tkinter.Label(trade_section, text="Enter Quantity:", bg="#151324",fg="#FFFFFF").pack(pady=(5,10))
        self.enter_quantity = tkinter.Entry(trade_section)
        self.enter_quantity.pack(pady=(10, 20))

        #Confirm trade button
        tkinter.Button(trade_section, text="Confirm Trade", command=self.confirm_trade, bg="#FFFFFF", fg="#000000").pack(pady=(20,10))

        #Update balance and logout button to switch page
        tkinter.Button(self, text="Update Balance", command=lambda: parent.open_frame(UpdateBalancePage),bg="#FFFFFF",fg="#000000").place(relx=1.0, rely=1.0, anchor="se", x=-40, y=-70)
        tkinter.Button(self, text="Logout", command=lambda: parent.open_frame(LoginPage), bg="#FFFFFF" , fg="#000000").place(relx=1.0,rely=1.0,anchor="se",  x=-20, y=-10)

    def update_asset_prices(self):
        """
        Update and display current asset prices consistently over a period of time
        """
        try:
            # Request asset prices from server
            client_socket.send(b'view asset')
            response = client_socket.recv(BUFSIZE).decode()

            if response.strip():
                # uses horizontal_price_format function to display the data in a line
                prices = self.horizontal_price_format(response)
                self.asset_price.config(text=prices)
            else:
                # Case no response is received
                self.asset_price.config(text="No response from server. Please try again.")
        except Exception as e:
                # Display error message if fetching price fails
            self.asset_price.config(text=f"Error fetching asset prices: {e}")


        self.after(5000, self.update_asset_prices)

    @staticmethod
    def horizontal_price_format(response):
        """
        Function is used to put data in horizontal/ straight line for display
        """
        lines = response.split("\n")
        formatted = []
        for line in lines:
            if ":" in line:
                separate = line.split(":")
                asset = separate[0].strip()
                price = separate[1].strip()
                formatted.append(f"{asset}: ${price}")
        return ", ".join(formatted)

    def set_selected_asset(self, asset):
        """
        Function to set selected asset
        """
        self.asset_var.set(asset)
        tkinter.messagebox.showinfo("Asset Selected", f"You selected: {asset}")



    def create_graph(self):
        """
        Function that create the graphs that display crypto prices and evolution
        """

        #Container frame for graph
        graph_container = tkinter.Frame(self, bg="#151324", width=800, height=800)
        graph_container.place(relx=0.5, rely=0.5, anchor="center")

        #Bitcoin graph
        bitcoin_graph_frame = tkinter.Frame(graph_container, bg="#151324", width=800, height=400)
        bitcoin_graph_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.bitcoin = Figure(figsize=(8, 4), dpi=100)
        self.bitcoin.patch.set_facecolor("black")
        self.bitcoin_ax = self.bitcoin.add_subplot(111)
        self.bitcoin_ax.set_facecolor("black")
        self.bitcoin_ax.set_title("Bitcoin Price", color="white")
        self.bitcoin_ax.set_xlabel("Date", color="white")
        self.bitcoin_ax.set_ylabel("Price (USD)", color="white")
        self.bitcoin_ax.tick_params(axis="x", colors="white")
        self.bitcoin_ax.tick_params(axis="y", colors="white")
        self.bitcoin_canvas = FigureCanvasTkAgg(self.bitcoin, master=bitcoin_graph_frame)
        self.bitcoin_canvas.get_tk_widget().pack(fill="both", expand=True)

        # Ethereum, Gold, and Silver Graph (Bottom)
        ethereum_graph_frame = tkinter.Frame(graph_container, bg="#151324", width=800, height=400)
        ethereum_graph_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.ethereum_fig = Figure(figsize=(8, 4), dpi=100)
        self.ethereum_fig.patch.set_facecolor("black")
        self.ethereum_ax = self.ethereum_fig.add_subplot(111)
        self.ethereum_ax.set_facecolor("black")
        self.ethereum_ax.set_title("Ethereum, Gold, and Silver Prices", color="white")
        self.ethereum_ax.set_xlabel("Date", color="white")
        self.ethereum_ax.set_ylabel("Price (USD)", color="white")
        self.ethereum_ax.tick_params(axis="x", colors="white")
        self.ethereum_ax.tick_params(axis="y", colors="white")
        self.ethereum_canvas = FigureCanvasTkAgg(self.ethereum_fig, master=ethereum_graph_frame)
        self.ethereum_canvas.get_tk_widget().pack(fill="both", expand=True)

        # Load crypto data from month before
        self.load_crypto_month()

    def load_crypto_month(self):
        """
        Load and plot data of crypto price for the last 30 days
        """
        try:
            # Fetch and plot Bitcoin data
            bitcoin_fetch = fetch_last_month_crypto_data("bitcoin")
            self.bitcoin_ax.plot(bitcoin_fetch["Timestamp"], bitcoin_fetch["Price"], color="blue", label="Bitcoin")
            self.bitcoin_ax.tick_params(axis="x", rotation=45)
            self.bitcoin_ax.legend(loc="upper left", fontsize="small", facecolor="black", edgecolor="white",
                                   labelcolor="white")
            self.bitcoin_canvas.draw()

            # Fetch and plot Ethereum data
            ethereum_fetch = fetch_last_month_crypto_data("ethereum")
            self.ethereum_ax.plot(ethereum_fetch["Timestamp"], ethereum_fetch["Price"], color="green", label="Ethereum")

            # Fetch and plot Gold data
            gold_fetch = fetch_last_month_crypto_data("tether-gold")  # CoinGecko uses "tether-gold" for Gold
            self.ethereum_ax.plot(gold_fetch["Timestamp"], gold_fetch["Price"], color="gold", label="Gold")

            # Fetch and plot Silver data
            silver_fetch = fetch_last_month_crypto_data("paxos-standard")  # Use appropriate ID for Silver if available
            self.ethereum_ax.plot(silver_fetch["Timestamp"], silver_fetch["Price"], color="silver", label="Silver")

            self.ethereum_ax.tick_params(axis="x", rotation=45)
            self.ethereum_ax.legend(loc="upper left", fontsize="small", facecolor="black", edgecolor="white", labelcolor="white")
            self.ethereum_canvas.draw()

        except Exception as e:
            tkinter.messagebox.showerror("Error", f"Failed to fetch data: {e}")

    def confirm_trade(self):
        """
         confirm trade for selected asset depending on their action
        """
        global username_when_login
        asset = self.asset_var.get()
        action = self.action_var.get().lower()

        try:
            # Check if quantity entered is valid for trading
            #Convert to float and ensure it is greater than zero
            quantity = float(self.enter_quantity.get().strip())
            if quantity <= 0:
                raise ValueError("Invalid Quantity")
        except ValueError:
            tkinter.messagebox.showerror("Error", "Invalid quantity. should be greater than zero")
            return

        trade_data = [username_when_login, action, asset, quantity]
        try:
            # Client send Trade to the server
            client_socket.send(b'Trade')

            client_trade = client_socket.recv(BUFSIZE).decode()
            if client_trade != "Ready for trade data":
                tkinter.messagebox.showerror("Error", "Server cannot trade")
                return

            client_socket.send(str(trade_data).encode())

            response = client_socket.recv(BUFSIZE).decode()
            tkinter.messagebox.showinfo("", response)
        except Exception as e:
            tkinter.messagebox.showerror("Error",f"{e}")

    def load_portfolio(self):
        """
        Function that load portfolio data from server and display it
        """
        global username_when_login

        client_socket.send(b'Load Portfolio')

        response = client_socket.recv(BUFSIZE).decode()

        if response != "Ready for portfolio":
            tkinter.messagebox.showerror("Error", "server not ready")
            return

        client_socket.send(username_when_login.encode())

        data_receive= client_socket.recv(BUFSIZE).decode()
        self.portfolio_display.delete(1.0,"end")
        self.portfolio_display.insert("end",f"{username_when_login}'s Portfolio:\n{data_receive}")

    def load_transactions(self):
        """
        Function that load transaction data from server and display  it
        """
        global username_when_login

        client_socket.send(b'View Transaction')
        response = client_socket.recv(BUFSIZE).decode()

        if response != "Ready for transaction":
            tkinter.messagebox.showerror("Error", "server not ready")
            return

        client_socket.send(username_when_login.encode())

        data_received = client_socket.recv(BUFSIZE).decode()
        self.transaction_display.delete(1.0,"end")
        self.transaction_display.insert("end", f"{username_when_login}'s Transaction History:\n{data_received}")


    def display_account(self):
        """
        Function display user balance and username
        """
        global username_when_login

        command = f"Display account:{username_when_login}"
        client_socket.send(command.encode())

        response = client_socket.recv(BUFSIZE).decode()
        if not response:
            self.account_detail.config(text="No account data received")
            return
        self.account_detail.config(text=f"Username: {username_when_login}\n {response}")

class UpdateBalancePage(tkinter.Frame):
    """
    Update balance page is used to for deposit and withdrawal of funds.
    """
    def __init__(self, parent):
        super().__init__(parent)


        self.bg_image = PhotoImage(file="UpdateBalanceback.png")

        #Display and load of background of update balance page
        self.canvas = tkinter.Canvas(self, width=800, height=600)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_image(0, 0, image=self.bg_image, anchor="nw")

        #Cancel button to switch page to main
        self.title_label = tkinter.Label(
            self,
            text="Update Balance",
            bg="#6900a3",
            fg="#FFFFFF",
            font=("Arial", 28, "bold")
        )
        self.title_label.place(relx=0.5, rely=0.1, anchor="center")
        self.update_balance_widget(parent)
        tkinter.Button(self,text="Cancel",command=lambda: parent.open_frame(MainPage),bg="#FFFFFF",fg="#000000",font=("Arial", 14),width=15).place(relx=0.5, rely=0.9, anchor="center")

    def update_balance_widget(self, parent):
        """
        Deposit and withdraw action widget
        positioning of widget
        """

        #Container for update balance action
        content_frame = tkinter.Frame(self, bg="#e3D9ff", bd=0)
        content_frame.place(relx=0.5, rely=0.5, anchor="center")
        action_container = tkinter.Frame(content_frame, bg="#e3D9ff")
        action_container.pack(pady=20)

        deposit_frame = tkinter.Frame(action_container, bg="#e3D9ff", width=300, height=200, relief="raised", bd=3)
        deposit_frame.pack(side="left", padx=40, pady=10)
        deposit_frame.pack_propagate(False)
        #Label, entry and button for deposit action
        tkinter.Label(deposit_frame, text="Deposit", bg="#e3D9ff", fg="#000000", font=("Arial", 18)).pack(pady=20)
        self.deposit_amount = tkinter.Entry(deposit_frame, font=("Arial", 16), width=15)
        self.deposit_amount.pack(pady=10)
        tkinter.Button(deposit_frame, text="Confirm", command=self.deposit_action, bg="#bf8bff", fg="#FFFFFF", font=("Arial", 16), width=10).pack(pady=20)

        withdraw_frame = tkinter.Frame(action_container, bg="#e3D9ff", width=300, height=200, relief="raised", bd=3)
        withdraw_frame.pack(side="right", padx=40, pady=10)
        withdraw_frame.pack_propagate(False)
        #Label, entry and button for withdrawal action
        tkinter.Label(withdraw_frame, text="Withdraw", bg="#e3D9ff", fg="#000000", font=("Arial", 18)).pack(pady=20)
        self.withdraw_amount = tkinter.Entry(withdraw_frame, font=("Arial", 16), width=15)
        self.withdraw_amount.pack(pady=10)
        tkinter.Button(withdraw_frame, text="Confirm", command=self.withdraw_action, bg="#bf8bff", fg="#FFFFFF", font=("Arial", 16), width=10).pack(pady=20)

    def deposit_action(self):
        self.update_balance_client("deposit")

    def withdraw_action(self):
        self.update_balance_client("withdraw")

    def update_balance_client(self, action):
        """
        Deposit or withdraw data is sent to the server to update user balance
        """
        global username_when_login

        if not username_when_login:
            messagebox.showerror("Error", "User not found")
            return
        try:

            if action == "deposit":
                amount = float(self.deposit_amount.get().strip())
            elif action == "withdraw":
                amount = float(self.withdraw_amount.get().strip())
            else:
                messagebox.showerror("Error", "Invalid action")
                return
            #Check if amount is greater from server
            if amount <= 0:
                messagebox.showerror("Error", "Invalid amount.")
                return
            client_socket.send(b'Update Balance')
            server_response = client_socket.recv(BUFSIZE).decode()
            if server_response != "Ready for balance update":
                messagebox.showerror("Error", "Server not ready for balance update")
                return
            transaction_client = f"{username_when_login}:{action}:{amount}"
            client_socket.send(transaction_client.encode())
            response = client_socket.recv(BUFSIZE).decode()
            #message display successful from server
            messagebox.showinfo("Success", response)
        except ValueError:
            messagebox.showerror("Error", "Invalid amount")


if __name__ == '__main__':

    app = CryptoTrading()
    app.mainloop()
    client_socket.close()