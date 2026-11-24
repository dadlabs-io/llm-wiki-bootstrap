# tallybox-ledger

A small double-entry ledger library for Python. Post balanced transactions to named accounts and read back balances.

## Example

    ledger = Ledger()
    ledger.post("rent", debit="expenses", credit="cash", amount=1200)
    ledger.balance("cash")   # -1200

## Notes

Amounts are whole numbers of the smallest currency unit. A posting with an amount of zero or less is rejected.
