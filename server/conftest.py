# conftest.py: the tests run in memory, always. Credentials in the environment (AWS_*) would switch Send__Config to S3
# and send requests to a real bucket; they are hidden here so that no test can reach one (Issues__Send #287).
import os
for name in ('AWS_ACCESS_KEY_ID', 'AWS_SECRET_ACCESS_KEY', 'AWS_SESSION_TOKEN', 'AWS_PROFILE', 'AWS_CA_BUNDLE'):
    os.environ.pop(name, None)
os.environ['SEND__STORAGE_MODE'] = 'memory'
