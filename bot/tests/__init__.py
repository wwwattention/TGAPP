import logging

# Expected warnings would hide the real ones. Tests check them with assertLogs.
logging.getLogger().addHandler(logging.NullHandler())
