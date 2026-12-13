workers = 1
threads = 4
bind = "0.0.0.0:5000"

accesslog = "-"
errorlog = "-"
loglevel = "info"


def post_worker_init(worker):
    from app import start_monitoring
    start_monitoring()
    worker.log.info("CloudPulse background monitoring started")
