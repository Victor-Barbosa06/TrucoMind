import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote
from Routes.Router import Router

class RequestHandler(BaseHTTPRequestHandler):

    router = Router()

    def do_GET(self):
        self.handle_request()

    def do_POST(self):
        self.handle_request()

    def handle_request(self):

        parsed_url = urlparse(self.path)

        if parsed_url.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
    
        path_parts = [unquote(p) for p in parsed_url.path.strip("/").split("/")]

        if len(path_parts) >= 2:
            
            controller_name = path_parts[0]
            action_name = path_parts[1]
            params = path_parts[2:]
        else:
            self.send_error_response(400, "URL inválida")
            return

        route_path = f"/{controller_name}/{action_name}"
        response = self.router.dispatch(route_path, params)

        try:
            resp_dict = json.loads(response)
            status_code = resp_dict.get("status", 500)
        except Exception:

            status_code = 500

            resp_dict = {
                "success": False,
                "status": 500,
                "message": "Erro interno no servidor",
            }

            response = json.dumps(resp_dict, ensure_ascii=False)

        self.send_response(status_code)
        self.send_header("Content-type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(response.encode("utf-8"))

    def send_error_response(self, status, message):

        error = {
            "success": False,
            "status": status,
            "message": message,
        }

        self.send_response(status)
        self.send_header("Content-type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(error, ensure_ascii=False).encode("utf-8"))