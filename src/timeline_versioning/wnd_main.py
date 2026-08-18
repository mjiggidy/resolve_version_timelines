class MainWindow:
	
	def __init__(self, ui_manager):
		
		self._ui = ui_manager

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

	def get_new_tree_item(self) -> object:
		
		item = self._tree_status.NewItem()
		self._tree_status.AddTopLevelItem(item)

		return item
