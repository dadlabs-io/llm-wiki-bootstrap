import json
import sys

from toolcache import ToolCache


def main(argv):
    cache = ToolCache()
    hits = 0
    with open(argv[1], encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            call = json.loads(line)
            if cache.lookup(call["tool"], call["args"]) is not None:
                hits += 1
            else:
                cache.store(call["tool"], call["args"], call["result"])
    print(hits, "hits")


if __name__ == "__main__":
    main(sys.argv)
