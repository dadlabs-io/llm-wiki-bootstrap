class Ledger:
    def __init__(self):
        self._balances = {}

    def post(self, memo, debit, credit, amount):
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._balances[debit] = self._balances.get(debit, 0) + amount
        self._balances[credit] = self._balances.get(credit, 0) - amount

    def balance(self, account):
        return self._balances.get(account, 0)
