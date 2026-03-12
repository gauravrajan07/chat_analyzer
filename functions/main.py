import os
if os.name == "nt" and "APPDATA" not in os.environ:
    os.environ["APPDATA"] = os.path.expanduser("~\\AppData\\Roaming")


# No longer need google.auth for this method
import traceback
from firebase_functions import https_fn
from firebase_admin import initialize_app
from flask import Flask, request
from datetime import datetime
from gspread.exceptions import SpreadsheetNotFound

initialize_app()
app = Flask(__name__)

@app.route('/')
def hello_world():
    return 'Hello, World! The server is running.'

@app.route('/webhook', methods=['POST'])
def webhook():
    import gspread
    
    try:
        print("Webhook called.")
        # --- AUTHENTICATE USING THE JSON KEY FILE ---
        print("Authenticating with service_account.json...")
        gc = gspread.service_account(filename="service_account.json")
        
        spreadsheet = gc.open("Project Chat Analyzer Data")
        updates_sheet = spreadsheet.worksheet("Updates")
        print("Authentication successful and spreadsheet found.")

        # ... (rest of the code is the same)
        data = request.get_json()
        sender = data.get('sender', 'Unknown Sender')
        message = data.get('message', 'No Message')
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_row = ["", "", timestamp, sender, message]
        updates_sheet.append_row(new_row)
        
        print("Successfully wrote to Google Sheet.")
        return "OK", 200

    except SpreadsheetNotFound:
        error_message = "Error: The spreadsheet named 'Project Chat Analyzer Data' was not found. Please check the name and sharing settings."
        print(error_message)
        return error_message, 500
    except Exception as e:
        print("An unexpected error occurred:")
        print(traceback.format_exc())
        return "An unexpected error occurred", 500

@https_fn.on_request()
def web_app(req: https_fn.Request) -> https_fn.Response:
    with app.request_context(req.environ):
        return app.full_dispatch_request()