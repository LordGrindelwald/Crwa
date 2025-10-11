from enum import Enum


class NovelStatus(str, Enum):
    UNKNOWN = "Unknown"
    ONGOING = "Ongoing"
    COMPLETED = "Completed"
    HIATUS = "Hiatus"
    DISCONTINUED = "Discontinued"


class JobStatus(str, Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"


class RunState(str, Enum):
    setup = "setup"
    login = "login"
    searching = "searching"
    parsing = "parsing"
    downloading = "downloading"
    processing = "processing"
    binding = "binding"
    packing = "packing"
    finished = "finished"


class UserRole(str, Enum):
    admin = "admin"
    user = "user"

