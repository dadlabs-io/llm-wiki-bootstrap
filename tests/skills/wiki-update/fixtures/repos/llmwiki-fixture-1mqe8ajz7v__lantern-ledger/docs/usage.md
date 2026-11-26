# Using lantern-ledger

Create a `Ledger`, call `post(debit, credit, cents)` for each movement of money, and read an account with
`balance(account)`. Amounts are whole cents and must be positive. `trial_balance()` returns the sum of all
balances, which stays 0 while every movement is posted through `post`.

The ledger lives in memory only: nothing is written to disk, and a new `Ledger()` starts empty.
