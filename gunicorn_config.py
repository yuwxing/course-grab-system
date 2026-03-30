import multiprocessing

bind = "0.0.0.0:5000"

workers = multiprocessing.cpu_count() * 2 + 1

worker_class = "sync"

worker_connections = 1000

max_requests = 1000
max_requests_jitter = 50

timeout = 120

keepalive = 5

accesslog = "-"
errorlog = "-"
loglevel = "info"

preload_app = True

def on_starting(server):
    print("Starting gunicorn server...")

def on_reload(server):
    print("Reloading gunicorn server...")

def worker_int(worker):
    print(f"Worker {worker.pid} interrupted")

def worker_abort(worker):
    print(f"Worker {worker.pid} aborted")
