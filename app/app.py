from http.server import HTTPServer
from socketserver import ThreadingMixIn
from Routes.RequestHandler import RequestHandler

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):

    @classmethod
    def run(cls, handler_class=RequestHandler, host='localhost', port=80):
        server_address = (host, port)
        httpd = cls(server_address, handler_class)
        
        print(f"\nServidor rodando em http://{host}/ (CTRL+C para parar)")

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor encerrado.")
            httpd.server_close()

if __name__ == "__main__":
    ThreadedHTTPServer.run()
