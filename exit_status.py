class ExitStatus:

    def __init__(self):
        self.exit = False

    def set_status(self, status):
        self.exit = status

    def get_status(self):
        return self.exit

    def handler(self, signum, frame):
        self.set_status(True)
