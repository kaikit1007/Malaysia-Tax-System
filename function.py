import csv
import os
import pandas as pd

#Saves the User ID, IC Number, and Password to the CSV file with headers.
def save_new_user(user_id, ic_number, password):
    file_exists = os.path.isfile("database.csv")

    with open("database.csv", "a", newline='') as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(["User ID", "IC Number", "Password"])

        writer.writerow([user_id, ic_number, password])

#Check the user id and last 4 digit of ic
def verify_user(user_id, last_4_ic):
    try:
        with open("database.csv", "r") as file:
            reader = csv.reader(file)

            if os.path.isfile("database.csv") and os.path.getsize("database.csv") > 0:
                next(reader, None)

            for row in reader:
                if len(row) == 3:
                    saved_username = row[0]
                    saved_ic = row[1]
                    saved_pass = row[2]

                    if user_id.strip() == saved_username.strip() and last_4_ic.strip() == saved_pass.strip():
                        return saved_ic
        return False
    except FileNotFoundError:
        return False


#calculate the tax and limit the miximum
def calculate_total_relief(spouse, children, medical, lifestyle, education, parental):
    total_relief = 9000.00

    total_relief += min(spouse, 4000.00)
    total_relief += min(medical, 8000.00)
    total_relief += min(lifestyle, 2500.00)
    total_relief += min(education, 7000.00)
    total_relief += min(parental, 5000.00)

    valid_children = min(children, 12)
    total_relief += (valid_children * 8000.00)

    return total_relief

#calculate the tax payable
def calculate_tax(income, tax_relief):
    chargeable_income = income - tax_relief

    if chargeable_income <= 0:
        return 0.00

    tax = 0.00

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
#save data to csv
def save_to_csv(data, filename="tax_records.csv"):
    string_data = {k: str(v) for k, v in data.items()}
    df = pd.DataFrame([string_data])

    if not os.path.isfile(filename):
        df.to_csv(filename, index=False)
    else:
        df.to_csv(filename, mode='a', header=False, index=False)

#read data from csv
def read_from_csv(filename="tax_records.csv"):
    if not os.path.isfile(filename):
        return None
    return pd.read_csv(filename, dtype=str)