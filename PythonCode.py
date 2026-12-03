import csv
from datetime import datetime
import os

DATA_FILE = "expenses.csv"
BUDGET_FILE = "budget.csv"
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Education", "Health", "Entertainment", "Other"]

def create_files():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", newline="") as f:
            csv.writer(f).writerow(["date", "type", "category", "amount", "description"])
    if not os.path.exists(BUDGET_FILE):
        with open(BUDGET_FILE, "w", newline="") as f:
            csv.writer(f).writerow(["month", "budget"])

def get_valid_amount(prompt):
    while True:
        try:
            amount = float(input(prompt))
            if amount > 0: return amount
            print("Amount must be greater than zero.")
        except ValueError: print("Please enter a valid number.")

def get_valid_date():
    while True:
        s = input("Enter date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(s, "%Y-%m-%d"); return s
        except ValueError: print("Invalid date. Use YYYY-MM-DD.")

def add_transaction():
    print("1. Income\n2. Expense")
    choice = input("Choose transaction type: ").strip()
    if choice not in ("1","2"): print("Invalid choice."); return
    kind = "Income" if choice=="1" else "Expense"
    date_text = get_valid_date()
    if kind=="Income": category="Income"
    else:
        print("Categories:", ", ".join(CATEGORIES))
        category=input("Enter category: ").strip().title() or "Other"
    amount=get_valid_amount("Enter amount (Rs.): ")
    desc=input("Enter a short description: ").strip()
    with open(DATA_FILE,"a",newline="") as f:
        csv.writer(f).writerow([date_text,kind,category,amount,desc])
    print("Transaction saved!")

def read_transactions():
    with open(DATA_FILE,newline="") as f: return list(csv.DictReader(f))

def set_budget():
    month=input("Enter month (YYYY-MM): ").strip()
    try: datetime.strptime(month,"%Y-%m")
    except ValueError: print("Invalid month."); return
    amount=get_valid_amount("Enter monthly budget (Rs.): ")
    rows=[]
    if os.path.exists(BUDGET_FILE):
        with open(BUDGET_FILE,newline="") as f: rows=list(csv.DictReader(f))
    rows=[r for r in rows if r["month"]!=month]
    rows.append({"month":month,"budget":str(amount)})
    with open(BUDGET_FILE,"w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=["month","budget"]); writer.writeheader(); writer.writerows(rows)
    print("Budget saved.")

def get_budget(month):
    if os.path.exists(BUDGET_FILE):
        with open(BUDGET_FILE,newline="") as f:
            for row in csv.DictReader(f):
                if row["month"]==month: return float(row["budget"])
    return None

def summary():
    month=input("Enter month (YYYY-MM): ").strip()
    try: datetime.strptime(month,"%Y-%m")
    except ValueError: print("Invalid month."); return
    rows=[r for r in read_transactions() if r["date"].startswith(month)]
    income=sum(float(r["amount"]) for r in rows if r["type"]=="Income")
    expense=sum(float(r["amount"]) for r in rows if r["type"]=="Expense")
    print(f"\nSummary for {month}\nIncome: Rs. {income:.2f}\nExpenses: Rs. {expense:.2f}\nBalance: Rs. {income-expense:.2f}")
    totals={}
    for r in rows:
        if r["type"]=="Expense": totals[r["category"]]=totals.get(r["category"],0)+float(r["amount"])
    if totals:
        print("\nCategory-wise spending:")
        for c,v in sorted(totals.items(),key=lambda x:x[1],reverse=True): print(f"{c}: Rs. {v:.2f}")
        c=max(totals,key=totals.get); print(f"Highest category: {c} (Rs. {totals[c]:.2f})")
    else: print("No expenses recorded.")
    budget=get_budget(month)
    if budget is None: print("No budget set for this month.")
    else:
        remaining=budget-expense
        print(f"Budget: Rs. {budget:.2f}\nRemaining: Rs. {remaining:.2f}")
        if expense>budget:
            print("ALERT: Budget exceeded. Review non-essential spending.")
        elif expense>=0.8*budget:
            print("ALERT: At least 80% of your budget is used. Track remaining expenses.")
        else: print("You are within budget.")

def view_transactions():
    rows=read_transactions()
    if not rows: print("No transactions."); return
    for r in rows: print(f"{r['date']} | {r['type']} | {r['category']} | Rs. {float(r['amount']):.2f} | {r['description']}")

def main():
    create_files()
    while True:
        print("\n=== PERSONAL EXPENSE AND BUDGET ANALYZER ===\n1. Add income/expense\n2. Set monthly budget\n3. Monthly summary\n4. View transactions\n5. Exit")
        choice=input("Choose: ").strip()
        if choice=="1": add_transaction()
        elif choice=="2": set_budget()
        elif choice=="3": summary()
        elif choice=="4": view_transactions()
        elif choice=="5": print("Goodbye!"); break
        else: print("Invalid choice.")
if __name__=="__main__": main()
