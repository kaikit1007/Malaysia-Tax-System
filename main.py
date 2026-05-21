import function
import time


# Help in error handling
def get_valid_float(prompt):
    while True:
        raw_input = input(prompt)
        cleaned_input = raw_input.replace(',', '').strip()
        try:
            value = float(cleaned_input)
            if value < 0:
                print("[ERROR] Amount cannot be negative. Try again.")
            else:
                return value
        except ValueError:
            print(f"[ERROR] '{raw_input}' is invalid! Please enter numbers only (e.g., 5000 or 5000.50).")


def get_valid_int(prompt):
    while True:
        raw_input = input(prompt)
        cleaned_input = raw_input.replace(',', '').strip()
        try:
            value = int(cleaned_input)
            if value < 0:
                print("[ERROR] Number cannot be negative. Try again.")
            else:
                return value
        except ValueError:
            print(f"[ERROR] '{raw_input}' is invalid! Please enter a whole number (e.g., 2).")


def main():
    MAIN_MENU_OPTIONS = ('1', '2', '3')
    SUB_MENU_OPTIONS = ('1', '2', '3')

    logged_in_users = set()

    while True:
        print("\n==================================================")
        print("    MALAYSIA TAX CALCULATION SYSTEM (MAIN)")
        print("==================================================")
        print("1. Register (New User)")
        print("2. Login (Existing User)")
        print("3. Exit")
        print("--------------------------------------------------")

        choice = input("Select an option (1-3): ")

        if choice not in MAIN_MENU_OPTIONS:
            print("\n[ERROR] Invalid choice. Please type 1, 2, or 3.")
            continue

        # Register by using user id and ic
        if choice == '1':
            print("\n==============================================")
            print("               USER REGISTRATION              ")
            print("==============================================")
            user_id = input("Create a User ID: ")

            while True:
                ic_number = input("Enter your 12-digit IC Number: ")
                if len(ic_number) == 12 and ic_number.isdigit():
                    break
                else:
                    print("\n[ERROR] Invalid IC! You must enter EXACTLY 12 numbers.")

            expected_password = ic_number[-4:]
            print(f"(Hint: Your password must be {expected_password})")

            password = input("Enter password to confirm: ")

            if password == expected_password:
                function.save_new_user(user_id, ic_number, password)
                print(f"\n[SUCCESS] Registered! Welcome to the system, {user_id}")
            else:
                print("\n[ERROR] Registration failed. Password does not match.")

        # Login with user id & ic last 4 digit
        elif choice == '2':
            print("\n==============================================")
            print("                  USER LOGIN                  ")
            print("==============================================")

            failed_attempts = 0

            while True:
                input_user_id = input("Enter your User ID: ")
                input_password = input("Enter the last 4 digits of your IC: ")

                # Verifies user by using Username and Last 4 digits.
                matched_ic = function.verify_user(input_user_id, input_password)

                if matched_ic:
                    print("\n[SUCCESS] Login successful!")
                    user_id = input_user_id
                    ic_number = matched_ic
                    logged_in_users.add(ic_number)
                    break

                # To record the fail attempts time and give punish
                else:
                    failed_attempts += 1
                    print('\n[ERROR] Fail to login. Incorrect User ID or password.')
                    print("Total failed attempts:", failed_attempts)

                    if failed_attempts >= 3:
                        print("\n[WARNING] Maximum attempts reached.")
                        lockout_seconds = (failed_attempts - 2) * 30
                        print(f"System locked! Please wait for {lockout_seconds} seconds...")

                        for remaining in range(lockout_seconds, 0, -1):
                            print(f"\rRemaining lockout time: {remaining}s...", end="")
                            time.sleep(1)

                        print("\n\nLockout period ended. Please try again.\n")

                    print("----------------------------------------")

            # Option for user to select what they want to do now
            while True:
                print("\n==============================================")
                print(f"        USER DASHBOARD - WELCOME {user_id.upper()}        ")
                print("==============================================")
                print("1. Calculate New Tax")
                print("2. Check Previous Tax Records")
                print("3. Logout & Return to Main Menu")
                print("----------------------------------------------")

                sub_choice = input("Select an option (1-3): ")

                if sub_choice not in SUB_MENU_OPTIONS:
                    print("\n[ERROR] Invalid option. Please enter 1, 2, or 3.")
                    continue

                if sub_choice == '1':
                    print("\n--- 1. TAX ENTRY ---")
                    income = get_valid_float("Enter your Annual Income (RM): ")

                    print("\n--- 2. TAX RELIEFS ---")
                    print("(Enter 0 if a category does not apply to you)")
                    spouse = get_valid_float("Spouse relief claimed (RM): ")
                    children = get_valid_int("Number of eligible children: ")
                    medical = get_valid_float("Medical expenses for serious illness (RM): ")
                    lifestyle = get_valid_float("Lifestyle purchases (e.g., PC, Books) (RM): ")
                    education = get_valid_float("Education fees (RM): ")
                    parental = get_valid_float("Parental care (RM): ")

                    total_relief = function.calculate_total_relief(
                        spouse, children, medical, lifestyle, education, parental
                    )
                    tax_payable = function.calculate_tax(income, total_relief)

                    chargeable_income = income - total_relief
                    if chargeable_income < 0:
                        chargeable_income = 0.00

                    tax_record = {
                        "Income": income,
                        "Relief": total_relief,
                        "Chargeable": chargeable_income,
                        "Tax Payable": tax_payable
                    }

                    print("\n==============================================")
                    print("                 TAX RESULTS                  ")
                    print("==============================================")
                    print(f"Annual Income         : RM {tax_record['Income']:,.2f}")
                    print(f"Total Relief          : RM {tax_record['Relief']:,.2f} (Includes base)")
                    print(f"Chargeable Income     : RM {tax_record['Chargeable']:,.2f}")
                    print(f"Total Tax Need to PAY : RM {tax_record['Tax Payable']:,.2f}")
                    print("==============================================")

                    # --- BEAUTIFUL HEADERS AUTO-SAVE ---
                    save_data = {
                        "User ID": user_id,
                        "Total Income": f"RM {income:,.2f}",
                        "Tax Relief": f"RM {total_relief:,.2f}",
                        "Tax Payable": f"RM {tax_payable:,.2f}",
                        "ic_hidden": ic_number
                    }
                    function.save_to_csv(save_data)
                    print("[INFO] Current tax record has been securely auto-saved.")

                # Read the record from the csv file
                elif sub_choice == '2':
                    df = function.read_from_csv()
                    if df is not None:
                        # Clean column spaces but maintain case checking for headers
                        df.columns = df.columns.str.strip()
                        df['ic_hidden'] = df['ic_hidden'].astype(str).str.strip()

                        # Filter using our hidden key
                        user_data = df[df['ic_hidden'] == str(ic_number).strip()].copy()

                        if user_data.empty:
                            print("\n[INFO] You don't have any past tax records yet.")
                        else:
                            print("\n==========================================================================")
                            print("                        MY PRIVATE TAX HISTORY                            ")
                            print("==========================================================================")

                            # Create perfectly padded uniform columns for printing
                            print(f"{'User ID':<15} | {'Total Income':<18} | {'Tax Relief':<15} | {'Tax Payable':<15}")
                            print("--------------------------------------------------------------------------")

                            for index, row in user_data.iterrows():
                                print(
                                    f"{row['User ID']:<15} | {row['Total Income']:<18} | {row['Tax Relief']:<15} | {row['Tax Payable']:<15}")
                            print("==========================================================================")
                    else:
                        print("\n[INFO] No data entries found in the system database.")

                elif sub_choice == '3':
                    print("\nLogging out from user account...")
                    break

        elif choice == '3':
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()