import sys

from web_reader import fetch_markdown


def main(url: str):
    try:
        md = fetch_markdown(url)
        print(len(md))
        return 0
    except Exception as e:
        print("Error:", e)
        return 1


if __name__ == "__main__":
    url = "https://github.com/alexeygrigorev/minsearch"
    if len(sys.argv) > 1:
        url = sys.argv[1]
    raise SystemExit(main(url))
