"""
macmonium CLI entry point.
"""

from macmonium.app import MacMonium


def main():
    app = MacMonium()
    app.start()


if __name__ == "__main__":
    main()
