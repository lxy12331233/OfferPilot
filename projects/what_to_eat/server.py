from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


if __name__ == "__main__":
    root = Path(__file__).parent
    server = ThreadingHTTPServer(("127.0.0.1", 8000), SimpleHTTPRequestHandler)
    server.RequestHandlerClass.directory = str(root)
    print("今天吃什么已启动：http://localhost:8000")
    server.serve_forever()

