import json
import sys

from dedupe import offer


def load_events(path):
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                yield json.loads(line)


def main(argv):
    for event in load_events(argv[1]):
        if offer(event["id"]):
            print(json.dumps(event))


if __name__ == "__main__":
    main(sys.argv)
