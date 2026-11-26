"""lantern-ledger: a small double-entry ledger kept in memory."""
from collections import defaultdict


class Ledger:
    def __init__(self):
        self.balances = defaultdict(int)
        self.entries = []

    def post(self, debit, credit, cents):
        """Move cents from the debit account to the credit account and record the entry."""
        if cents <= 0:
            raise ValueError("amount must be positive")
        self.balances[debit] -= cents
        self.balances[credit] += cents
        self.entries.append((debit, credit, cents))

    def balance(self, account):
        return self.balances[account]

    def trial_balance(self):
        """Every posting moves equal amounts both ways, so the sum of all balances is always 0."""
        return sum(self.balances.values())
