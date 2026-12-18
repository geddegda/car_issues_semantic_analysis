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
