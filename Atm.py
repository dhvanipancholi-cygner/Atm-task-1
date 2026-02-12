# ## Task 

# - Get Credit Card Or Debit Card Number From User.
# - User Will Withdraw Amount.
# - Withdraw Amount must be divided by 100.
# - Withdraw Amount is must be less than ATM Amount.
# - The withdrawal amount should be In the multiplication of the Smallest Available note.
# - Display Recent Transaction Details (Amount and all notes count).
# - Create History of All Transaction made by User (Amount and all notes count).
# -------------------------------------------------------------------


import mysql.connector

mydb = mysql.connector.connect(
  host="localhost",
  user="root",
  password="",
  database = "Atm"
)

mycursor = mydb.cursor(dictionary=True)


# ----------------User table-----------------
# mycursor.execute("CREATE TABLE users (user_id INT AUTO_INCREMENT PRIMARY KEY, user_name VARCHAR(50), credit_card_no VARCHAR(16) UNIQUE,atm_pin VARCHAR(4),user_balance INT)")

# mycursor.execute("SHOW TABLES")

# for x in mycursor:
#   print(x)

# ----------------Atm table-----------------
# mycursor.execute("CREATE TABLE atm ( atm_id INT PRIMARY KEY, note_100 INT, note_200 INT, note_500 INT, note_2000 INT, total_balance INT)")
# mycursor.execute("SHOW TABLES")

# for x in mycursor:
#   print(x)
  
  
# ----------------History Table-----------------
# mycursor.execute("CREATE TABLE history (history_id INT AUTO_INCREMENT PRIMARY KEY,user_id INT,withdraw_amount INT,note_100 INT,note_200 INT,note_500 INT,note_2000 INT,FOREIGN KEY (user_id) REFERENCES users(user_id))")
# mycursor.execute("SHOW TABLES")

# for x in mycursor:
#   print(x)


  
#---------- User insert record-------------

# sql = "INSERT INTO users (user_name, credit_card_no, atm_pin, user_balance) VALUES (%s, %s, %s, %s)"
# val = [
#     ('Dhvani', '1111111122222222', '1111', 23000),
#     ('Raj', '3333333344444444', '2222', 19000),
#     ('Neeta', '5555555566666666', '3333', 30000),
#     ('Sunay', '7777777788888888', '4444', 16000),
#     ('Mahir', '9999999900000000', '5555', 60000)
# ]
# mycursor.executemany(sql, val)

# mydb.commit()

# print(mycursor.rowcount, "rows was inserted.")

#---------------Atm insert record----------------

# sql = "INSERT INTO atm (atm_id, note_100, note_200, note_500, note_2000, total_balance) VALUES (%s, %s, %s, %s, %s, %s)"
# val = [
#     (1, 10, 25,15,15,43500),
# ]
# mycursor.executemany(sql, val)

# mydb.commit()

# print(mycursor.rowcount, "rows was inserted.")

def login_user():
    credit_card_no = int(input("Enter credit card no:"))
    atm_pin = int(input("Enter atm pin no:"))
    sql = "SELECT * FROM users where credit_card_no = %s AND atm_pin = %s"
    val = (credit_card_no, atm_pin)
    mycursor.execute(sql,val)
    result = mycursor.fetchone()
    return result

def get_atm_balance():
    sql = "SELECT * FROM atm where atm_id = 1"
    mycursor.execute(sql)
    result = mycursor.fetchone()
    return result


def withdraw(user):
    amount = int(input("Enter amount to withdraw: "))
    atm = get_atm_balance()
    
    if amount%100 != 0:
        print("enter the amount in multiples of 100")
        return
    if amount > user['user_balance']:
        print("Insufficient balance in your account")
        return
    if amount > atm['total_balance']:
        print("Insufficient balance in Atm")
        return

    
    notes = [2000, 500, 200, 100]
    atm_notes = {
        2000: atm["note_2000"],
        500: atm["note_500"],
        200: atm["note_200"],
        100: atm["note_100"] }
    
    used = {2000:0, 500:0, 200:0, 100:0}
    remaining = amount
    for n in notes:
        taken = min(remaining // n, atm_notes[n])
        used[n] = taken
        remaining -= taken*n

    if remaining != 0:
        print("Enter amount cannot be dispensed with available notes")
        return
        
    new_user_balance = user['user_balance'] - amount
    new_atm_balance = atm['total_balance'] - amount
    
     
    sql_atm = "UPDATE atm SET note_100 = note_100 - %s, note_200= note_200 - %s,note_500 =  note_500 - %s, note_2000 = note_2000 - %s, total_balance = %s where atm_id = 1"
    val_atm = (used[100],used[200],used[500],used[2000],new_atm_balance)
    mycursor.execute(sql_atm,val_atm)
    
    sql_user = "UPDATE users SET user_balance = %s where user_id = %s"
    val_user = (new_user_balance,user['user_id'])
    mycursor.execute(sql_user,val_user)
    mydb.commit()
    
    sql_history = "INSERT INTO history(user_id,withdraw_amount,note_100, note_200, note_500,note_2000)  VALUES (%s, %s, %s, %s, %s, %s)"
    val_history = (user['user_id'],amount,used[100],used[200],used[500],used[2000])
    mycursor.execute(sql_history,val_history)
    mydb.commit()
    print("Transaction recorded in History")


def show_recent_transaction(user):
    sql_rt = "SELECT * FROM history where user_id = %s ORDER BY history_id DESC LIMIT 1"
    val_rt = (user['user_id'],)
    mycursor.execute(sql_rt,val_rt)
    result = mycursor.fetchone()
    print(result)
    
def show_history(user):
    sql = "SELECT * FROM history where user_id = %s"
    val = (user['user_id'],)
    mycursor.execute(sql, val)
    result = mycursor.fetchall()
    for row in result:
        print(row)

def main():
    user = login_user()
    if not user:
        print("Invalid credit card number or Atm Pin")
        return
    print(f"welcome {user['user_name']}")
    while True:
        print("1.Withdraw")
        print("2.Show Recent transaction")
        print("3.Show Transaction history")
        print("4.Exit")
        choice = input("Enter your choice: ")
        if choice == '1':
            withdraw(user)
        elif choice == '2':
            show_recent_transaction(user)
        elif choice == '3':
            show_history(user)
        elif choice == '4':
            print("Exit")
            break
        else:
            print("Invalid choice")
            
main()  
