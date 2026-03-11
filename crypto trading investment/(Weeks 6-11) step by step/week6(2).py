def deposit_withdraw(username, amount, action):
    try:
        with open ("/Users/yudhishluchmun/Desktop/accounts.txt", "r") as file:
            account = file.readlines()
    except FileNotFoundError:
        print("File not found")
        return

    account_change = []
    search_user = False

    for line in account:
        acc_detail = line.strip().split(", ")
        acc_username = acc_detail[0]
        acc_password = acc_detail[1]
        acc_balance = float(acc_detail[2])

        if acc_username == username:
            search_user = True
            if action.lower() == "deposit":
                acc_balance += amount
                print(f'{amount} has been deposit. New balance is {acc_balance:.2f} .')

            elif action.lower() == "withdraw":
                if acc_balance >= amount:
                    acc_balance -= amount
                    print(f'{amount} has been withdraw. New balance is {acc_balance:.2f} .')

                else:
                 print("Withdrawal failed due to insufficient funds")
                 account_change.append(line)
                 continue

            else:
                print("Invalid action. Use 'deposit' or 'withdraw'")
                return


            account_changed = f'{acc_username},{acc_password},{acc_balance:.2f}\n'
            account_change.append(account_changed)
        else:
            account_change.append(line)


    if not search_user:
        print("User not found. Enter username correctly")
        return

    with open("/Users/yudhishluchmun/Desktop/accounts.txt","w") as file :
        file.writelines(account_change)




if __name__ == '__main__':
    deposit_withdraw("Yudhish",250,"withdraw")