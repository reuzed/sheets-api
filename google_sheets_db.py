"""
Google Sheets Database Interface
A simple Python interface to use Google Sheets as a database

Requirements:
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client

Setup:
1. Go to Google Cloud Console (console.cloud.google.com)
2. Create a new project or select existing one
3. Enable Google Sheets API
4. Create credentials (Service Account or OAuth2)
5. Download the credentials JSON file
"""

import json
from typing import List, Dict, Any, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google.oauth2.service_account import Credentials as ServiceAccountCredentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import os


class GoogleSheetsDB:
    """Simple interface to use Google Sheets as a database"""
    
    # Scopes needed for read/write access
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    
    def __init__(self, credentials_file: str, spreadsheet_id: str, use_service_account: bool = True):
        """
        Initialize the Google Sheets database interface
        
        Args:
            credentials_file: Path to credentials JSON file
            spreadsheet_id: Google Sheets ID (from the URL)
            use_service_account: True for service account, False for OAuth2
        """
        self.spreadsheet_id = spreadsheet_id
        self.credentials_file = credentials_file
        self.use_service_account = use_service_account
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API"""
        creds = None
        
        if self.use_service_account:
            # Service Account authentication (recommended for server applications)
            creds = ServiceAccountCredentials.from_service_account_file(
                self.credentials_file, scopes=self.SCOPES
            )
        else:
            # OAuth2 authentication (for user applications)
            token_file = 'token.json'
            
            if os.path.exists(token_file):
                creds = Credentials.from_authorized_user_file(token_file, self.SCOPES)
            
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, self.SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                
                # Save credentials for next run
                with open(token_file, 'w') as token:
                    token.write(creds.to_json())
        
        self.service = build('sheets', 'v4', credentials=creds)
    
    def create_sheet(self, sheet_name: str, headers: List[str]) -> bool:
        """
        Create a new sheet with headers
        
        Args:
            sheet_name: Name of the sheet to create
            headers: List of column headers
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Add new sheet
            request = {
                'requests': [{
                    'addSheet': {
                        'properties': {
                            'title': sheet_name
                        }
                    }
                }]
            }
            
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body=request
            ).execute()
            
            # Add headers
            self.write_row(sheet_name, headers, row_index=1)
            return True
            
        except HttpError as error:
            print(f"Error creating sheet: {error}")
            return False
    
    def write_row(self, sheet_name: str, data: List[Any], row_index: Optional[int] = None) -> bool:
        """
        Write a single row of data
        
        Args:
            sheet_name: Name of the sheet
            data: List of values to write
            row_index: Specific row to write to (1-indexed), None to append
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if row_index:
                range_name = f"{sheet_name}!A{row_index}"
                value_input_option = 'USER_ENTERED'
            else:
                range_name = f"{sheet_name}!A:A"
                value_input_option = 'USER_ENTERED'
            
            body = {
                'values': [data]
            }
            
            if row_index:
                result = self.service.spreadsheets().values().update(
                    spreadsheetId=self.spreadsheet_id,
                    range=range_name,
                    valueInputOption=value_input_option,
                    body=body
                ).execute()
            else:
                result = self.service.spreadsheets().values().append(
                    spreadsheetId=self.spreadsheet_id,
                    range=range_name,
                    valueInputOption=value_input_option,
                    body=body
                ).execute()
            
            return True
            
        except HttpError as error:
            print(f"Error writing row: {error}")
            return False
    
    def write_rows(self, sheet_name: str, data: List[List[Any]], start_row: int = 1) -> bool:
        """
        Write multiple rows of data
        
        Args:
            sheet_name: Name of the sheet
            data: List of rows (each row is a list of values)
            start_row: Row to start writing from (1-indexed)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            range_name = f"{sheet_name}!A{start_row}"
            
            body = {
                'values': data
            }
            
            result = self.service.spreadsheets().values().update(
                spreadsheetId=self.spreadsheet_id,
                range=range_name,
                valueInputOption='USER_ENTERED',
                body=body
            ).execute()
            
            return True
            
        except HttpError as error:
            print(f"Error writing rows: {error}")
            return False
    
    def read_all(self, sheet_name: str, include_headers: bool = True) -> List[List[Any]]:
        """
        Read all data from a sheet
        
        Args:
            sheet_name: Name of the sheet
            include_headers: Whether to include the header row
            
        Returns:
            List of rows (each row is a list of values)
        """
        try:
            range_name = f"{sheet_name}"
            
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=range_name
            ).execute()
            
            values = result.get('values', [])
            
            if not include_headers and values:
                return values[1:]  # Skip header row
            
            return values
            
        except HttpError as error:
            print(f"Error reading data: {error}")
            return []
    
    def read_rows(self, sheet_name: str, start_row: int = 1, end_row: Optional[int] = None) -> List[List[Any]]:
        """
        Read specific rows from a sheet
        
        Args:
            sheet_name: Name of the sheet
            start_row: Starting row (1-indexed)
            end_row: Ending row (1-indexed), None for all rows from start_row
            
        Returns:
            List of rows (each row is a list of values)
        """
        try:
            if end_row:
                range_name = f"{sheet_name}!A{start_row}:ZZ{end_row}"
            else:
                range_name = f"{sheet_name}!A{start_row}:ZZ"
            
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=range_name
            ).execute()
            
            return result.get('values', [])
            
        except HttpError as error:
            print(f"Error reading rows: {error}")
            return []
    
    def read_as_dict(self, sheet_name: str) -> List[Dict[str, Any]]:
        """
        Read data as a list of dictionaries (using headers as keys)
        
        Args:
            sheet_name: Name of the sheet
            
        Returns:
            List of dictionaries, each representing a row
        """
        try:
            data = self.read_all(sheet_name, include_headers=True)
            
            if not data:
                return []
            
            headers = data[0]
            rows = data[1:]
            
            result = []
            for row in rows:
                # Pad row with empty strings if shorter than headers
                padded_row = row + [''] * (len(headers) - len(row))
                row_dict = dict(zip(headers, padded_row))
                result.append(row_dict)
            
            return result
            
        except Exception as error:
            print(f"Error reading as dict: {error}")
            return []
    
    def find_rows(self, sheet_name: str, column: str, value: Any) -> List[Dict[str, Any]]:
        """
        Find rows where a specific column matches a value
        
        Args:
            sheet_name: Name of the sheet
            column: Column header to search in
            value: Value to search for
            
        Returns:
            List of matching rows as dictionaries
        """
        try:
            data = self.read_as_dict(sheet_name)
            return [row for row in data if row.get(column) == str(value)]
            
        except Exception as error:
            print(f"Error finding rows: {error}")
            return []
    
    def update_row_by_id(self, sheet_name: str, id_column: str, id_value: Any, 
                        updates: Dict[str, Any]) -> bool:
        """
        Update a row identified by an ID column
        
        Args:
            sheet_name: Name of the sheet
            id_column: Column to use as identifier
            id_value: Value to match in the ID column
            updates: Dictionary of column_name: new_value pairs
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Read all data to find the row
            all_data = self.read_all(sheet_name, include_headers=True)
            
            if not all_data:
                return False
            
            headers = all_data[0]
            
            # Find ID column index
            if id_column not in headers:
                print(f"Column '{id_column}' not found")
                return False
            
            id_col_index = headers.index(id_column)
            
            # Find the row to update
            for row_index, row in enumerate(all_data[1:], start=2):  # Start from row 2 (skip headers)
                if len(row) > id_col_index and row[id_col_index] == str(id_value):
                    # Update the row
                    updated_row = list(row)
                    
                    # Extend row if necessary
                    while len(updated_row) < len(headers):
                        updated_row.append('')
                    
                    # Apply updates
                    for col_name, new_value in updates.items():
                        if col_name in headers:
                            col_index = headers.index(col_name)
                            updated_row[col_index] = str(new_value)
                    
                    # Write the updated row
                    return self.write_row(sheet_name, updated_row, row_index)
            
            print(f"Row with {id_column}='{id_value}' not found")
            return False
            
        except Exception as error:
            print(f"Error updating row: {error}")
            return False
    
    def delete_row_by_id(self, sheet_name: str, id_column: str, id_value: Any) -> bool:
        """
        Delete a row identified by an ID column
        
        Args:
            sheet_name: Name of the sheet
            id_column: Column to use as identifier
            id_value: Value to match in the ID column
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # This is a simplified approach - clears the row content
            # For actual deletion, you'd need to use the batchUpdate API
            return self.update_row_by_id(sheet_name, id_column, id_value, 
                                       {col: '' for col in self.get_headers(sheet_name)})
            
        except Exception as error:
            print(f"Error deleting row: {error}")
            return False
    
    def get_headers(self, sheet_name: str) -> List[str]:
        """
        Get column headers from a sheet
        
        Args:
            sheet_name: Name of the sheet
            
        Returns:
            List of header names
        """
        try:
            data = self.read_rows(sheet_name, start_row=1, end_row=1)
            return data[0] if data else []
            
        except Exception as error:
            print(f"Error getting headers: {error}")
            return []


# Example usage
if __name__ == "__main__":
    # Initialize the database
    db = GoogleSheetsDB(
        credentials_file="sheets_credentials.json",
        spreadsheet_id="1BEnBw5Ymy0p4j-bpYLzZt6kLm17C6S5hblzp2t_nDoA",
        use_service_account=True
    )
    
    # Create a new sheet with headers
    headers = ["id", "name", "email", "age", "created_at"]
    db.create_sheet("users", headers)
    
    # Add some sample data
    sample_data = [
        ["1", "John Doe", "john@example.com", "30", "2024-01-15"],
        ["2", "Jane Smith", "jane@example.com", "25", "2024-01-16"],
        ["3", "Bob Johnson", "bob@example.com", "35", "2024-01-17"]
    ]
    
    for row in sample_data:
        db.write_row("users", row)
    
    # Read all data
    all_users = db.read_as_dict("users")
    print("All users:", all_users)
    
    # Find specific users
    young_users = db.find_rows("users", "age", "25")
    print("Users aged 25:", young_users)
    
    # Update a user
    db.update_row_by_id("users", "id", "1", {
        "name": "John Updated",
        "age": "31"
    })
    
    # Read updated data
    updated_user = db.find_rows("users", "id", "1")
    print("Updated user:", updated_user)