#!/usr/bin/env python3

import valutatrade_hub.cli.interfaces as cli


def main():
    app = cli.App()
    app.main_loop()

if __name__ == "__main__":
    main()