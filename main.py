import function
import time


def get_valid_float(prompt):
    """
    Continuously prompts the user for a numerical input (decimals allowed).
    It cleans the input by removing commas and uses try-except to prevent
    the program from crashing if the user accidentally types text (ValueError).
    Returns a positive float value.
    """
    while True:
        raw_input = input(prompt)
        # Remove commas so inputs like '5,000' can be converted to float safely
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
    """
    Continuously prompts the user for a whole number (no decimals).
    Used specifically for countable items, like the number of children.
    Returns a positive integer.
    """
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
    """
    The main driver function of the Malaysia Tax Calculation System.
    It manages the frontend text UI, user navigation, and connects to
    the backend logic inside function.py.
    """
    # Use tuples (immutable lists) to define valid menu choices strictly
    MAIN_MENU_OPTIONS = ('1', '2', '3')
    SUB_MENU_OPTIONS = ('1', '2', '3', '4')

    # Use a set to keep track of active sessions without duplicates
    logged_in_users = set()

    # --- MAIN MENU LOOP ---
    while True:
        print("\n==================================================")
        print("    MALAYSIA TAX CALCULATION SYSTEM (MAIN)")
        print("==================================================")
        print("1. Register (New User)")
        print("2. Login (Existing User)")
        print("3. Exit")
        print("--------------------------------------------------")

        choice = input("Select an option (1-3): ")

        # Validate top-level menu choice
        if choice not in MAIN_MENU_OPTIONS:
            print("\n[ERROR] Invalid choice. Please type 1, 2, or 3.")
            continue

        # --- OPTION 1: REGISTRATION ---
        if choice == '1':
            print("\n==============================================")
            print("               USER REGISTRATION              ")
            print("==============================================")
            user_id = input("Create a User ID: ")

            # Loop until exactly 12 digits are entered for the IC
            while True:
                ic_number = input("Enter your 12-digit IC Number: ")
                if len(ic_number) == 12 and ic_number.isdigit():
                    break
                else:
                    print("\n[ERROR] Invalid IC! You must enter EXACTLY 12 numbers.")

            # Auto-generate password requirement based on last 4 IC digits
            expected_password = ic_number[-4:]
            print(f"(Hint: Your password must be {expected_password})")

            password = input("Enter password to confirm: ")

            if password == expected_password:
                function.save_new_user(user_id, ic_number, password)
                print(f"\n[SUCCESS] Registered! Welcome to the system, {user_id}")
            else:
                print("\n[ERROR] Registration failed. Password does not match.")

        # --- OPTION 2: LOGIN ---
        elif choice == '2':
            print("\n==============================================")
            print("                  USER LOGIN                  ")
            print("==============================================")

            failed_attempts = 0

            # Login authentication loop with security lockout
            while True:
                input_user_id = input("Enter your User ID: ")
                input_password = input("Enter the last 4 digits of your IC: ")

                # Call backend to verify credentials. Returns full IC if successful.
                matched_ic = function.verify_user(input_user_id, input_password)

                if matched_ic:
                    print("\n[SUCCESS] Login successful!")
                    user_id = input_user_id
                    ic_number = matched_ic
                    logged_in_users.add(ic_number)
                    break

                # Handle failed login attempts
                else:
                    failed_attempts += 1
                    print('\n[ERROR] Fail to login. Incorrect User ID or password.')
                    print("Total failed attempts:", failed_attempts)

                    # Trigger lockout penalty if 3 or more failed attempts
                    if failed_attempts >= 3:
                        print("\n[WARNING] Maximum attempts reached.")
                        # Lockout formula: increases wait time dynamically
                        lockout_seconds = (failed_attempts - 2) * 30
                        print(f"System locked! Please wait for {lockout_seconds} seconds...")

                        # Real-time countdown timer using \r to overwrite the line
                        for remaining in range(lockout_seconds, 0, -1):
                            print(f"\rRemaining lockout time: {remaining}s...", end="")
                            time.sleep(1)

                        print("\n\nLockout period ended. Please try again.\n")

                    print("----------------------------------------")

            # --- USER DASHBOARD LOOP (Requires successful login) ---
            while True:
                print("\n==============================================")
                print(f"        USER DASHBOARD - WELCOME {user_id.upper()}        ")
                print("==============================================")
                print("1. Calculate New Tax")
                print("2. Check Previous Tax Records")
                print("3. Change My User ID")
                print("4. Logout & Return to Main Menu")
                print("----------------------------------------------")

                sub_choice = input("Select an option (1-4): ")

                # Validate dashboard menu choice
                if sub_choice not in SUB_MENU_OPTIONS:
                    print("\n[ERROR] Invalid option. Please enter 1, 2, 3, or 4.")
                    continue

                # --- SUB-OPTION 1: CALCULATE TAX ---
                if sub_choice == '1':
                    print("\n--- 1. TAX ENTRY ---")
                    income = get_valid_float("Enter your Annual Income (RM): ")

                    print("\n--- 2. TAX RELIEFS ---")
                    print("(Enter 0 if a category does not apply to you)")

                    # Gather specific user claims safely
                    spouse = get_valid_float("Spouse relief claimed (RM): ")
                    children = get_valid_int("Number of eligible children: ")
                    medical = get_valid_float("Medical expenses for serious illness (RM): ")
                    lifestyle = get_valid_float("Lifestyle purchases (e.g., PC, Books) (RM): ")
                    education = get_valid_float("Education fees (RM): ")
                    parental = get_valid_float("Parental care (RM): ")

                    # Pass gathered data to backend for legal limit calculation
                    total_relief = function.calculate_total_relief(
                        spouse, children, medical, lifestyle, education, parental
                    )
                    tax_payable = function.calculate_tax(income, total_relief)

                    # Ensure chargeable income doesn't drop below zero
                    chargeable_income = income - total_relief
                    if chargeable_income < 0:
                        chargeable_income = 0.00

                    # Package results into a dictionary for clean printing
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

                    # Package final strings to save to the CSV database
                    save_data = {
                        "User ID": user_id,
                        "Total Income": f"RM {income:,.2f}",
                        "Tax Relief": f"RM {total_relief:,.2f}",
                        "Tax Payable": f"RM {tax_payable:,.2f}",
                        "ic_hidden": ic_number
                    }
                    function.save_to_csv(save_data)
                    print("[INFO] Current tax record has been securely auto-saved.")

                # --- SUB-OPTION 2: VIEW HISTORY ---
                elif sub_choice == '2':
                    df = function.read_from_csv()
                    if df is not None:
                        # Clean column spaces to prevent Pandas matching errors
                        df.columns = df.columns.str.strip()
                        df['ic_hidden'] = df['ic_hidden'].astype(str).str.strip()

                        # Filter the database to only show records matching the current user's IC
                        user_data = df[df['ic_hidden'] == str(ic_number).strip()].copy()

                        if user_data.empty:
                            print("\n[INFO] You don't have any past tax records yet.")
                        else:
                            print("\n==========================================================================")
                            print("                        MY PRIVATE TAX HISTORY                            ")
                            print("==========================================================================")

                            # Print table headers with fixed width padding for neat alignment
                            print(f"{'User ID':<15} | {'Total Income':<18} | {'Tax Relief':<15} | {'Tax Payable':<15}")
                            print("--------------------------------------------------------------------------")

                            # Loop through the filtered rows and print the data
                            for index, row in user_data.iterrows():
                                print(
                                    f"{row['User ID']:<15} | {row['Total Income']:<18} | {row['Tax Relief']:<15} | {row['Tax Payable']:<15}")
                            print("==========================================================================")
                    else:
                        print("\n[INFO] No data entries found in the system database.")

                # --- SUB-OPTION 3: CHANGE USER ID ---
                elif sub_choice == '3':
                    print("\n--- CHANGE MY USER ID ---")
                    print(f"Current User ID: {user_id}")
                    new_id = input("Enter your NEW User ID: ").strip()

                    if not new_id:
                        print("[ERROR] User ID cannot be empty!")
                    elif new_id == user_id:
                        print("[INFO] That is already your current User ID.")
                    else:
                        # Update the backend files, then immediately update the frontend variable
                        function.update_user_id(user_id, new_id, ic_number)
                        user_id = new_id
                        print(f"\n[SUCCESS] Your User ID has been changed to: {user_id}")

                # --- SUB-OPTION 4: LOGOUT ---
                elif sub_choice == '4':
                    print("\nLogging out from user account...")
                    break  # Breaks the inner loop, returning to main menu

        # --- OPTION 3: EXIT SYSTEM ---
        elif choice == '3':
            print("\nGoodbye!")
            break  # Breaks the outer loop, terminating the program


# Boilerplate code to ensure main() only runs if this script is executed directly
if __name__ == "__main__":
    main()