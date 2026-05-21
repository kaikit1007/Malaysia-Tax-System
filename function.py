import csv
import os
import pandas as pd


# --- PHASE 1: REGISTRATION, LOGIN & PROFILE ---

def save_new_user(user_id, ic_number, password):
    """
    Saves a new user's registration details to the database.
    If the file is being created for the first time, it writes the column headers first.
    """
    # Check if the file already exists on the computer
    file_exists = os.path.isfile("database.csv")

    # Open in 'a' (append) mode to add new users without deleting old ones
    with open("database.csv", "a", newline='') as file:
        writer = csv.writer(file)

        # If it's a brand new file, write the title headers at the top
        if not file_exists:
            writer.writerow(["User ID", "IC Number", "Password"])

        # Save the actual user data as a new row
        writer.writerow([user_id, ic_number, password])


def verify_user(user_id, last_4_ic):
    """
    Checks the user's login credentials against the database.
    Returns the full IC number if login is successful, or False if it fails.
    """
    try:
        # Open in 'r' (read) mode to safely check the data without changing it
        with open("database.csv", "r") as file:
            reader = csv.reader(file)

            # Skip the very first row (the title headers) so we don't try to log in as "User ID"
            if os.path.isfile("database.csv") and os.path.getsize("database.csv") > 0:
                next(reader, None)

            # Loop through every user row in the file
            for row in reader:
                if len(row) == 3:
                    saved_username = row[0]
                    saved_ic = row[1]
                    saved_pass = row[2]

                    # Strip hidden spaces and check if the inputs match the saved data
                    if user_id.strip() == saved_username.strip() and last_4_ic.strip() == saved_pass.strip():
                        return saved_ic  # Return full IC to track this user's session
        return False
    except FileNotFoundError:
        # Prevent the program from crashing if no one has registered yet
        return False


def update_user_id(old_user_id, new_user_id, ic_number):
    """
    Uses Pandas to find the user in both databases and updates their User ID.
    This ensures both their login account and old tax records show the new name.
    """
    # 1. Update the login credentials database
    if os.path.isfile("database.csv"):
        # Load file as pure text (dtype=str) so IC numbers don't lose their starting '0'
        df_auth = pd.read_csv("database.csv", dtype=str)

        # Clean up any accidental hidden spaces in the column headers
        df_auth.columns = df_auth.columns.str.strip()

        # Locate the exact row using the IC number, and overwrite the User ID column
        df_auth.loc[df_auth['IC Number'].str.strip() == str(ic_number).strip(), 'User ID'] = new_user_id
        df_auth.to_csv("database.csv", index=False)  # Save changes without adding messy index numbers

    # 2. Update the historical tax records database
    if os.path.isfile("tax_records.csv"):
        df_tax = pd.read_csv("tax_records.csv", dtype=str)
        df_tax.columns = df_tax.columns.str.strip()

        df_tax.loc[df_tax['ic_hidden'].str.strip() == str(ic_number).strip(), 'User ID'] = new_user_id
        df_tax.to_csv("tax_records.csv", index=False)


# --- PHASE 2: TAX CALCULATION LOGIC ---

def calculate_total_relief(spouse, children, medical, lifestyle, education, parental):
    """
    Adds up all the tax relief claims while strictly enforcing the legal maximum limits.
    """
    # Everyone gets an automatic base personal relief of RM 9,000
    total_relief = 9000.00

    # Use min() to prevent users from claiming more than the legal maximum
    total_relief += min(spouse, 4000.00)
    total_relief += min(medical, 8000.00)
    total_relief += min(lifestyle, 2500.00)
    total_relief += min(education, 7000.00)
    total_relief += min(parental, 5000.00)

    # Children relief is RM 8,000 per child, capped at a maximum of 12 children
    valid_children = min(children, 12)
    total_relief += (valid_children * 8000.00)

    return total_relief


def calculate_tax(income, tax_relief):
    """
    Subtracts relief from income to find Chargeable Income, then applies
    the progressive Malaysian tax bracket percentages to find the final tax payable.
    """
    chargeable_income = income - tax_relief

    # If relief is higher than income, they owe RM 0 tax
    if chargeable_income <= 0:
        return 0.00

    tax = 0.00

    # Progressive tax brackets (calculate tax only on the amount within that bracket)
    if chargeable_income <= 5000:
        tax = 0.00
    elif chargeable_income <= 20000:
        tax = (chargeable_income - 5000) * 0.01
    elif chargeable_income <= 35000:
        tax = 150 + ((chargeable_income - 20000) * 0.03)
    elif chargeable_income <= 50000:
        tax = 600 + ((chargeable_income - 35000) * 0.08)
    elif chargeable_income <= 70000:
        tax = 1800 + ((chargeable_income - 50000) * 0.11)
    else:
        tax = 4000 + ((chargeable_income - 70000) * 0.19)

    return tax


# --- PHASE 3: DATA STORAGE LOGIC ---

def save_to_csv(data, filename="tax_records.csv"):
    """
    Takes the calculated tax record, converts all data into text strings,
    and appends it to the bottom of the tax_records.csv file.
    """
    # Convert all numbers in the dictionary into strings to prevent formatting errors
    string_data = {k: str(v) for k, v in data.items()}

    # Create a Pandas table layout (DataFrame) with 1 row of data
    df = pd.DataFrame([string_data])

    # If the file doesn't exist, create it. Otherwise, append (mode='a') to the bottom
    if not os.path.isfile(filename):
        df.to_csv(filename, index=False)
    else:
        df.to_csv(filename, mode='a', header=False, index=False)


def read_from_csv(filename="tax_records.csv"):
    """
    Safely loads the entire tax history file into the system's memory
    so the main program can search through it.
    """
    if not os.path.isfile(filename):
        return None  # Return nothing if no data has ever been saved

    # Load the whole file, forcing everything to load as pure text (dtype=str)
    return pd.read_csv(filename, dtype=str)