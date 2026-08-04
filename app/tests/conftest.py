import sys
import os

# Set testing environment variable before importing any app components
os.environ["TESTING"] = "1"

def pytest_configure(config):
    if sys.platform.startswith('win'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
            sys.stderr.reconfigure(encoding='utf-8')
        except AttributeError:
            pass
