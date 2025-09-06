import json

class AppController:

    DEBUG = True

    def response(self, func=None, *args, **kwargs):

        try:
            response = {
                "success": True,
                "status": 200,
                "data": func(*args, **kwargs)
            }
        except Exception as e:

            response = {
                "success": False,
                "status": getattr(e, "status", 500),
                "message": str(e),
            }

            if self.DEBUG:

                import traceback
                response["error"] = traceback.format_exc()

        return json.dumps(response, ensure_ascii=False)        