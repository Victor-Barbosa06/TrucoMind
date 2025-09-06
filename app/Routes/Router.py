import os
import importlib.util
import inspect
import json
from Controllers.AppController import AppController

class Router:

    _instance = None

    def __new__(cls, controllers_path="Controllers"):

        if cls._instance is None:
            
            cls._instance = super(Router, cls).__new__(cls)
            cls._instance.routes = {}
            cls._instance.registerControllers(controllers_path)

        return cls._instance

    def registerControllers(self, controllers_path="Controllers"):

        for file in os.listdir(controllers_path):

            if file.endswith(".py") and file != "AppController.py":

                module_name = file[:-3]
                file_path = os.path.join(controllers_path, file)

                spec = importlib.util.spec_from_file_location(module_name, file_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                for _, cls in inspect.getmembers(module, inspect.isclass):

                    if issubclass(cls, AppController) and cls.__name__ != "AppController":

                        instance = cls()
                        prefix = cls.__name__

                        if prefix.endswith("Controller"):
                            prefix = prefix[:-10]

                        for method_name, method in inspect.getmembers(instance, inspect.ismethod):

                            if not method_name.startswith("_"):

                                path = f"/{prefix}/{method_name}"
                                
                                def wrapper(params=[], method=method, instance=instance):

                                    sig = inspect.signature(method)
                                    param_count = len(sig.parameters)
                                    params_to_pass = params[:param_count]
                                    return instance.response(method, *params_to_pass)

                                self.routes[path] = wrapper

    def dispatch(self, path, params=[]):

        route = self.routes.get(path)

        if route:
            return route(params)
        else:
            return json.dumps({
                "success": False,
                "status": 404,
                "message": f"Rota {path} não encontrada",
            })

    def allRoutes(self):
        return self.routes
