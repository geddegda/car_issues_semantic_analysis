import getpass
import oracledb
import os


connection = oracledb.connect(
    config_dir=os.environ['DBWALLET'],
    user=os.environ['DBUSER'],
    password=os.environ['DBPASS'],
    dsn=os.environ['DBDSN'],
    wallet_location=os.environ['DBWALLET'],
    wallet_password=os.environ['WALLETPASS']
    )

def store_complaints(complaints_assessed: list) -> None:
    with connection:
        with connection.cursor() as cursor:
            print("Kicking off the save in ADB")
            try:
                cursor.executemany("""insert into guillaume.complaints_assessments (id, customer, submodule, priority, rationale) values (seq_complaints.NEXTVAL, :customer, :submodule, :priority, :rationale)""", complaints_assessed)
            except Exception as e:
                print(e)
            else:
                print(cursor.rowcount, "Rows inserted")
            connection.commit()









