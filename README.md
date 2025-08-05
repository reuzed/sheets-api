## Goals

Allow use of a google sheet as a simple database for low traffic websites, bundled with uv for install in other projects.
Locally install as
`uv add --editable /Users/reuben/Documents/Javascript/sheets-api`

## API

Create an instance with

```python
db = GoogleSheetsDB(
    credentials_file="sheets_credentials.json",
    spreadsheet_id="1BEnBw5Ymy0p4j-bpYLzZt6kLm17C6S5hblzp2t_nDoA",
    use_service_account=True
)
```

Call the following functions:

- Create a new sheet with headers - `create_sheet(sheet_name: str, headers: list[str])`
- Add some sample data - `write_row(sheet_name: str, row: list[str])`
- Read all data - `read_as_dict(sheet_name: str) -> dict[]`
- Find specific users - `find_rows(sheet_name: str, column: str, value: str)`
- Update a user - `update_row_by_id(sheet_name: str, id_column: str, id_value: str, updates: dict)`
- TODO fill this out and decide on what we want the API to be
