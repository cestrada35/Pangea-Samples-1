import os
import sys

from django.apps import AppConfig


class SamplesConfig(AppConfig):
    name = "samples"

    def ready(self):
        # runserver's autoreloader starts a parent and a child process, and ready() runs in
        # both. Only seed in the child (RUN_MAIN) so we don't seed twice.
        is_runserver = len(sys.argv) > 1 and sys.argv[1] == "runserver"
        if is_runserver and (os.environ.get("RUN_MAIN") == "true" or "--noreload" in sys.argv):
            from .seed import seed

            seed()