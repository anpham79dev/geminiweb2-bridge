class JobError(Exception):
    """A job's error. retry=True if running it again might succeed."""

    def __init__(self, message: str, retry: bool = False):
        super().__init__(message)
        self.retry = retry
