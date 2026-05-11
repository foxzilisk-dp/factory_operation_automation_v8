# Code Explain Notes - English B1

## connect_db()
This function opens SQLite database.

## run_sql()
This function runs CREATE, INSERT, UPDATE.

## read_sql()
This function reads data and returns a table.

## seed_data()
This function adds demo data when database is empty.

## parse_barcode()
This function checks barcode and splits it to part, lot, serial.

## judge_pcb_result()
This function checks tester values and returns PASS or FAIL.

## classify_wbs_status()
This function separates:
- Schedule Gap
- Waiting Upstream
- Bottleneck
- Critical Path

## add_audit()
This function records who changed data.

## UNIQUE
Serial is UNIQUE. This blocks duplicate serial.

## WHERE
WHERE selects the row to update.
Without WHERE, all rows may change.
