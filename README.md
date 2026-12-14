# Semantic Analysis
We semantically analyse input complaints and triage them ready for further human action
inputs are located in the uploads folder

Install
python -m venv .env
pip install -r requirements

Auth
Calling onto the OCI gen ai endpoints requires an OCI config file, please refer to configurations.py

Launch
python main.py

Using an Ubuntu26


Flask related files
Ignore front.py and templates folder at the moment these are just flask related elements required to setup a upload front end.
