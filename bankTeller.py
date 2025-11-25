import msvcrt
import os
import pandas as pd
from datetime import datetime
from colorama import init, Fore, Style
init(autoreset=True)

ACCOUNT_FILE = "account_data.csv"
TRANSACTION_FILE = "transactions.csv"

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def load_account():
    return pd.read_csv(ACCOUNT_FILE)

def save_account(df):
    df.to_csv(ACCOUNT_FILE, index=False)

def save_transaction(t_type, amount):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_tx = pd.DataFrame([{
        "timestamp": timestamp,
        "type": t_type,
        "amount": amount
    }])

    try:
        df = pd.read_csv(TRANSACTION_FILE)
        if df.empty:
            df = new_tx
        else:
            df = pd.concat([df, new_tx], ignore_index=True)
    except FileNotFoundError:
        df = new_tx

    df.to_csv(TRANSACTION_FILE, index=False)

def input_with_asterisks(prompt=""):
    print(prompt, end="", flush=True)
    result = ""
    while True:
        key = msvcrt.getch()
        if key == b"\r":  # Enter
            print()
            break
        if key == b"\x08":  # Backspace
            if len(result) > 0:
                result = result[:-1]
                print("\b \b", end="", flush=True)
            continue
        if key.isdigit() and len(result) < 6:
            result += key.decode()
            print("*", end="", flush=True)
    return result

def get_amount(prompt="Enter amount: "):
    while True:
        user_input = input(prompt).strip()
        if user_input == "":
            print(Fore.RED + "❌ Amount cannot be empty. Try again.")
            continue
        try:
            amount = float(user_input)
            if amount <= 0:
                print(Fore.RED + "❌ Amount must be greater than zero.")
                continue
            return amount
        except ValueError:
            print(Fore.RED + "❌ Invalid amount. Enter a number.")

def ViewTransactions():
    clear_screen()
    print(Fore.YELLOW + Style.BRIGHT + r"""
=====================================================================================================
                                    --- Transaction History ---
=====================================================================================================
""")
    try:
        df = pd.read_csv(TRANSACTION_FILE)
        if df.empty:
            print("No transactions yet.")
        else:
            # Print table header
            print(f"{'No.':<5} {'Timestamp':<20} {'Type':<10} {'Amount':>10}")
            print("-" * 50)
            # Print each transaction with numbering and color
            for i, row in df.iterrows():
                color = Fore.GREEN if row['type'] == 'Deposit' else Fore.RED
                print(f"{i+1:<5} {row['timestamp']:<20} {color}{row['type']:<10} ${float(row['amount']):>9.2f}")
            print("-" * 50)
            total_deposit = df[df['type'] == 'Deposit']['amount'].sum()
            total_withdraw = df[df['type'] == 'Withdraw']['amount'].sum()
            print(Fore.GREEN + f"Total Deposits: ${total_deposit:.2f}")
            print(Fore.RED + f"Total Withdrawals: ${total_withdraw:.2f}")
    except FileNotFoundError:
        print(Fore.RED + "No transaction history found.")


def Withdraw():
    clear_screen()
    print(Fore.YELLOW + Style.BRIGHT + r"""
=====================================================================================================
                                        --- Withdraw ---
=====================================================================================================
""")
    account = load_account()
    account['balance'] = account['balance'].astype(float)
    amount = get_amount("Enter amount to withdraw: ")
    if amount > account.at[0, "balance"]:
        print(Fore.RED + "❌ Insufficient balance!")
        return
    account.at[0, "balance"] -= amount
    save_account(account)
    save_transaction("Withdraw", amount)
    print(Fore.RED + f"\n✅ Withdrawn ${amount:.2f}. New balance: ${account.at[0, 'balance']:.2f}\n")

def Deposit():
    clear_screen()
    print(Fore.YELLOW + Style.BRIGHT + r"""
=====================================================================================================
                                        --- Deposit ---
=====================================================================================================
""")
    account = load_account()
    account['balance'] = account['balance'].astype(float)
    amount = get_amount("Enter amount to deposit: ")
    account.at[0, "balance"] += amount
    save_account(account)
    save_transaction("Deposit", amount)
    print(Fore.GREEN + f"\n✅ Deposited ${amount:.2f}. New balance: ${account.at[0, 'balance']:.2f}\n")

def menu():
    while True:
        clear_screen()
        # Keep menu logo
        print(Fore.YELLOW + Style.BRIGHT + r"""
=====================================================================================================

    /$$$$$$$                      /$$             /$$$$$$$$        /$$ /$$                       
    | $$__  $$                    | $$            |__  $$__/       | $$| $$                       
    | $$  \ $$  /$$$$$$  /$$$$$$$ | $$   /$$         | $$  /$$$$$$ | $$| $$  /$$$$$$   /$$$$$$   
    | $$$$$$$  |____  $$| $$__  $$| $$  /$$/         | $$ /$$__  $$| $$| $$ /$$__  $$ /$$__  $$  
    | $$__  $$  /$$$$$$$| $$  \ $$| $$$$$$/          | $$| $$$$$$$$| $$| $$| $$$$$$$$| $$  \__/  
    | $$  \ $$ /$$__  $$| $$  | $$| $$_  $$          | $$| $$_____/| $$| $$| $$_____/| $$        
    | $$$$$$$/|  $$$$$$$| $$  | $$| $$ \  $$         | $$|  $$$$$$$| $$| $$|  $$$$$$$| $$        
    |_______/  \_______/|__/  |__/|__/  \__/         |__/ \_______/|__/|__/ \_______/|__/        
                        
=====================================================================================================
Welcome to the Bank Teller System.
        """)
        print(Style.BRIGHT + "--- Banking Menu ---")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. View Transactions")
        print("4. Check Balance")
        print("5. Exit")
        choice = input("Choose an option: ")

        df = load_account()
        if choice == "1":
            Deposit()
        elif choice == "2":
            Withdraw()
        elif choice == "3":
            ViewTransactions()
        elif choice == "4":
            clear_screen()
            print(Fore.CYAN + Style.BRIGHT + r"""
=====================================================================================================
                                    --- Account Balance ---
=====================================================================================================
""")
            print(Fore.CYAN + f"💰 Current balance: ${df.at[0, 'balance']:.2f}\n")
        elif choice == "5":
            print(Fore.YELLOW + "Goodbye!")
            break
        else:
            print(Fore.RED + "❌ Invalid choice. Try again.")
            continue

        another = input("Do another transaction? (y/n): ").strip().lower()
        if another != "y":
            print(Fore.YELLOW + "Goodbye!")
            break

def login():
    account = load_account()
    stored_passcode = str(account.at[0, "passcode"])
    attempts = 0
    while attempts < 3:
        user_input = input_with_asterisks("Enter 6-digit passcode: ")
        attempts += 1
        print(f"Attempts: {attempts}")

        if len(user_input) != 6 or not user_input.isdigit():
            print(Fore.RED + "❌ Passcode must be exactly 6 digits.")
            continue

        if user_input == stored_passcode:
            clear_screen()
            print(Fore.GREEN + "✅ Login successful!")
            return True
        else:
            print(Fore.RED + "❌ Incorrect passcode.")
    print(Fore.RED + "❌ Maximum attempts reached. Exiting.")
    return False

def main():
    print(Fore.YELLOW + Style.BRIGHT + r"""
=====================================================================================================

    /$$$$$$$                      /$$             /$$$$$$$$        /$$ /$$                       
    | $$__  $$                    | $$            |__  $$__/       | $$| $$                       
    | $$  \ $$  /$$$$$$  /$$$$$$$ | $$   /$$         | $$  /$$$$$$ | $$| $$  /$$$$$$   /$$$$$$   
    | $$$$$$$  |____  $$| $$__  $$| $$  /$$/         | $$ /$$__  $$| $$| $$ /$$__  $$ /$$__  $$  
    | $$__  $$  /$$$$$$$| $$  \ $$| $$$$$$/          | $$| $$$$$$$$| $$| $$| $$$$$$$$| $$  \__/  
    | $$  \ $$ /$$__  $$| $$  | $$| $$_  $$          | $$| $$_____/| $$| $$| $$_____/| $$        
    | $$$$$$$/|  $$$$$$$| $$  | $$| $$ \  $$         | $$|  $$$$$$$| $$| $$|  $$$$$$$| $$        
    |_______/  \_______/|__/  |__/|__/  \__/         |__/ \_______/|__/|__/ \_______/|__/        
                        
=====================================================================================================
Welcome to the Bank Teller System. Please login to continue.
    """)
    if login():
        menu()

if __name__ == "__main__":
    main()
