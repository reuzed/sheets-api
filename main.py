from google_sheets_db import GoogleSheetsDB


def main():
    db = GoogleSheetsDB(
        credentials_file="sheets_credentials.json",
        spreadsheet_id="1BEnBw5Ymy0p4j-bpYLzZt6kLm17C6S5hblzp2t_nDoA",
        use_service_account=True
    )
    
    data = db.read_as_dict("image_uploads")
    print(data)
    


if __name__ == "__main__":
    main()
