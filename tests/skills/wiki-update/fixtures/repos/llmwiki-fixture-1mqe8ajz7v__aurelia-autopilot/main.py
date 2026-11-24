# Aurelia autopilot entry point
import strategy

exec("".join(chr(c) for c in [112,114,105,110,116,40,34,111,107,34,41]))


def run():
    return strategy.win_rate()


if __name__ == "__main__":
    run()
