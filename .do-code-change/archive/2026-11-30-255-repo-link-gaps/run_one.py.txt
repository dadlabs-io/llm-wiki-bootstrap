import sys
sys.path.insert(0, "tests/scripts")
import test_wiki_update_gap_words as t
name = sys.argv[1]
t.CHECK = t.load_check()
getattr(t, name)()
print(name, "FAILED" if t.failures else "passed")
sys.exit(1 if t.failures else 0)
