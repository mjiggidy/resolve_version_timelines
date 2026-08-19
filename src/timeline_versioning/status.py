import enum

class ItemStatus(enum.StrEnum):

	QUEUED       = "Queued"
	PROCESSING   = "Processing..."
	SKIPPED      = "Skipped"
	VERSIONED_UP = "Versioned Up"
	ARCHIVED     = "Archived"
	NOT_ARCHIVED = "Archive Failed"