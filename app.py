import streamlit as st
import json
import random
import string
from pathlib import Path

# ------------------ BANK CLASS ------------------

class Bank:
    database = "data.json"
    data = []

    # Load data safely
    if Path(database).exists():
        try:
            with open(database, "r") as f:
                data = json.load(f)
        except json.JSONDecodeError:
            data = []
    else:
        data = []

    @staticmethod
    def __update():
        with open(Bank.database, "w") as f:
            json.dump(Bank.data, f, indent=4)

    @classmethod
    def __accountgenerate(cls):
        while True:
            alpha = random.choices(string.ascii_letters, k=3)
            num = random.choices(string.digits, k=3)
            spchar = random.choices("!@#$%^&*", k=1)
            acc = alpha + num + spchar
            random.shuffle(acc)
            acc_no = "".join(acc)

            # Ensure uniqueness
            if not any(i["accountNo"] == acc_no for i in Bank.data):
                return acc_no

    # ------------------ METHODS ------------------

    def createaccount(self, name, age, email, pin):
        if not name or not email:
            return False, "All fields are required"

        if age < 18:
            return False, "Age must be 18 or above"

        if not pin.isdigit() or len(pin) != 4:
            return False, "PIN must be exactly 4 digits"

        info = {
            "name": name,
            "Age": age,
            "E-mail": email,
            "PIN": int(pin),
            "accountNo": Bank.__accountgenerate(),
            "balance": 0
        }

        Bank.data.append(info)
        Bank.__update()
        return True, info

    def authenticate(self, acc, pin):
        if not pin.isdigit():
            return None
        for user in Bank.data:
            if user["accountNo"] == acc and user["PIN"] == int(pin):
                return user
        return None

    def deposit(self, acc, pin, amount):
        user = self.authenticate(acc, pin)
        if not user:
            return False, "Invalid account or PIN"

        if amount <= 0 or amount > 10000:
            return False, "Deposit must be between 1 and 10000"

        user["balance"] += amount
        Bank.__update()
        return True, user["balance"]

    def withdraw(self, acc, pin, amount):
        user = self.authenticate(acc, pin)
        if not user:
            return False, "Invalid account or PIN"

        if amount > user["balance"]:
            return False, "Insufficient balance"

        user["balance"] -= amount
        Bank.__update()
        return True, user["balance"]

    def delete_account(self, acc, pin):
        user = self.authenticate(acc, pin)
        if not user:
            return False

        Bank.data.remove(user)
        Bank.__update()
        return True


bank = Bank()

# ------------------ STREAMLIT UI ------------------

st.set_page_config(page_title="Bank App", page_icon="🏦")
st.title("🏦 Bank Management System")

menu = st.sidebar.selectbox(
    "Select Option",
    (
        "Create Account",
        "Deposit Money",
        "Withdraw Money",
        "View Details",
        "Delete Account",
    ),
)

# ------------------ CREATE ACCOUNT ------------------

if menu == "Create Account":
    st.subheader("Create New Account")

    name = st.text_input("Name")
    age = st.number_input("Age", min_value=1, step=1)
    email = st.text_input("Email")
    pin = st.text_input("4 Digit PIN", type="password")

    if st.button("Create Account"):
        success, result = bank.createaccount(name, age, email, pin)
        if success:
            st.success("Account created successfully 🎉")
            st.write("**Account Number:**", result["accountNo"])
        else:
            st.error(result)

# ------------------ DEPOSIT ------------------

elif menu == "Deposit Money":
    st.subheader("Deposit Money")

    acc = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")
    amount = st.number_input("Amount", min_value=1)

    if st.button("Deposit"):
        success, msg = bank.deposit(acc, pin, amount)
        if success:
            st.success(f"Deposit successful 💰\n\nBalance: {msg}")
        else:
            st.error(msg)

# ------------------ WITHDRAW ------------------

elif menu == "Withdraw Money":
    st.subheader("Withdraw Money")

    acc = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")
    amount = st.number_input("Amount", min_value=1)

    if st.button("Withdraw"):
        success, msg = bank.withdraw(acc, pin, amount)
        if success:
            st.success(f"Withdrawal successful 💸\n\nBalance: {msg}")
        else:
            st.error(msg)

# ------------------ DETAILS ------------------

elif menu == "View Details":
    st.subheader("Account Details")

    acc = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")

    if st.button("View Details"):
        user = bank.authenticate(acc, pin)
        if user:
            st.json(user)
        else:
            st.error("Invalid account number or PIN")

# ------------------ DELETE ------------------

elif menu == "Delete Account":
    st.subheader("Delete Account ⚠️")

    acc = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")

    if st.button("Delete Account"):
        if bank.delete_account(acc, pin):
            st.success("Account deleted successfully ❌")
        else:
            st.error("Invalid account number or PIN")
