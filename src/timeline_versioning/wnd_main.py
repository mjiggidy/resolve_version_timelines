import logging
from .status import ItemStatus

ITEM_STATUS_ICONS:dict[ItemStatus, str] = {
	ItemStatus.QUEUED: "",
	ItemStatus.PROCESSING: "⏳",
	ItemStatus.SKIPPED: "❌",
	ItemStatus.VERSIONED_UP: "✅️",
	ItemStatus.NOT_ARCHIVED: "☑️",
	ItemStatus.ARCHIVED: "✅️",
}
"""Status icon for a given `ItemStatus`"""

class MainWindow:
	
	def __init__(self, ui_manager):
		
		self._ui = ui_manager

		self._item_queue:list[object] = []

		self._cmb_version_type = self._ui.ComboBox({"Events": {}, "Weight": 0})
		self._btn_go           = self._ui.Button({
			"ID": "btn_go",
			"Weight": 0,
			"Text": "Go",
			"Events": {"Clicked": True,},
		})

		self._chk_archive     = self._ui.CheckBox({
			"Weight": 0,
			"Checked": False,
			"Text": "Archive old reel",
			"Events": {},
		})

		self._chk_disable     = self._ui.CheckBox({
			"Weight": 0,
			"Checked": False,
			"Text": "Disable old reel",
			"ToolTip": "NOPE. Resovle API limitation.",
			"Enabled": False,
			"Events": {},
		})
		
		self._lay_controls = self._ui.HGroup({}, [
			self._cmb_version_type,
			self._chk_disable,
			self._chk_archive,
			self._ui.HGap(),
			self._btn_go

		])


		self._tree_status = self._ui.Tree({
			"Weight": 20,
			"AlternatingRowColors":True,
#			"SortingEnabled":True,
			"ItemsExpandable": False,
			"ColumnCount": 3,
#			"HeaderLabels":["Original Reel","Status"],
			"RootIsDecorated": False,
			"UniformRowHeights": True,
			"Indentation": False,
			"Events": {},
		})

		self._tree_status.SetHeaderLabels([
			"",
			"Original Reel",
			"Status",
			"Notes",
		])

		self._tree_status.ColumnWidth[0] = 24
		self._tree_status.ColumnWidth[1] = 200
		self._tree_status.ColumnWidth[2] = 100

		self._lay_main = self._ui.VGroup([self._lay_controls, self._tree_status])
		
	
	def status_tree(self) -> object:
		"""Get the status treeview"""

		return self._tree_status
	
	def version_selector(self) -> object:
		
		return self._cmb_version_type
	
	def archive_selector(self) -> object:
		
		return self._chk_archive
	
	def disable_timeline_selector(self) -> object:
		
		return self._chk_disable
	
	def go_button(self) -> object:
		
		return self._btn_go
	
	def layout(self) -> object:
		
		return self._lay_main
	
	def set_label(self, text:str):
		
		self._lbl.Text = text

#	def get_new_tree_item(self) -> object:
#		
#		item = self._tree_status.NewItem()
#		self._tree_status.AddTopLevelItem(item)
#
#		return item

	def set_controls_enabled(self, is_enabled:bool=True):
		"""Toggle window button state"""

		self.go_button().Enabled        = is_enabled
		self.archive_selector().Enabled = is_enabled
		self.version_selector().Enabled = is_enabled

	def add_item(self, media_pool_item:object, initial_status:ItemStatus=ItemStatus.QUEUED, initial_message:str|None=None):
		"""Add a new clip item to the queue"""

		if media_pool_item in self._item_queue:

			logging.getLogger(__name__).debug("Media pool object already in list: %s", media_pool_item.GetName())
			return

		self._item_queue.append(media_pool_item)

		tree_item = self.status_tree().NewItem()

		tree_item.Text[1] = media_pool_item.GetName()

		self.status_tree().AddTopLevelItem(tree_item)

		self.set_item_status(media_pool_item, initial_status, initial_message)

	def set_item_status(self, media_pool_item:object, status:ItemStatus, message:str|None=None):

		if media_pool_item not in self._item_queue:
			
			clip_name = media_pool_item.GetName()

			logging.getLogger(__name__).error("Media pool item %s not in queue", clip_name)
			raise ValueError(f"Media pool item {clip_name} not in queue")

		tree_item = self.status_tree().TopLevelItem(self._item_queue.index(media_pool_item))

		tree_item.Text[0] = ITEM_STATUS_ICONS.get(status, "")
		tree_item.Text[2] = str(status)
		tree_item.Text[3] = "" if message is None else message