# Appendix D — Bug Diary

| Item | Entry |
|---|---|
| Member / date | Brenda Lyn Suan (112957); 9–10 December 2026 project testing period; exact fix date to confirm against commit |
| Error message or wrong behaviour | `ResourceWarning: unclosed database` and Windows `WinError 32` during database cleanup. |
| What I first thought the cause was | Not recorded contemporaneously; a plausible initial hypothesis was that the temporary database was still open. Member to confirm. |
| What I tried | Reviewed the SQLite connection lifecycle and tested the revised connection management using the automated suite. Exact sequence of earlier attempts is not recorded. |
| Actual cause and fix | SQLite connection context managers handle transactions but do not automatically close connections. The fix uses a ClosingConnection subclass with cleanup in finally and passes it as the connection factory. |
| OOP idea I understand better now | Suggested reflection for member confirmation: inheritance and method overriding can extend an existing class while preserving its transaction behaviour through super(). The finally block ensures cleanup even if an exception occurs. |

## Before / after code

Before (simplified illustration of the default connection behaviour, not a verbatim historical diff):
```python
c = sqlite3.connect(self.path, timeout=12)
```

After (RV 1 storage.py, lines 17–31):
```python
class ClosingConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()

# Inside Repository.connect:
c = sqlite3.connect(self.path, timeout=12, factory=ClosingConnection)
```

Evidence: `test_results.txt`; [commit 44b79b2](https://github.com/eviaaee/KMK2213-OOP-Borneo-Builders/commit/44b79b25bc425888d19aefbba2129a3ca74d1b21). RV 1 local regression suite: 46 passed, 3 subtests passed in 4.01s. This is later regression evidence, not a rerun of the historical failing version.
