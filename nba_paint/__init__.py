import os

# NumPy's maths library reserves about 30 MB per CPU thread. We never use it.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
