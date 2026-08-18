import logging
from resolvecommon import versioning, itemtypes
from resolvecommon.session import bmd, fusion, resolve

from . import wnd_main

MAIN_WINDOW_ID = "com.glowingpixel.Versioner"
ARCHIVE_PATH   = "00 REELS/zArchived Reels/REEL {reel_number} ARCHIVE"

VERSION_TYPES_SELECTION = [{"type":v, "name": v.name.title() + " Version Up   "} for v in versioning.VersionParts]

def on_close(event:dict):
#	print(event)
	logging.getLogger(__name__).info("Goodbye.  And hey -- thanks.")
	dispatcher.ExitLoop(0)



try:
	project    = resolve.GetProjectManager().GetCurrentProject()
	ui         = fusion.UIManager
	dispatcher = bmd.UIDispatcher(ui)

except Exception as e:
	logging.getLogger(__name__).critical("Could not connect to project: %s", str(e))

def worker(version_part=versioning.VersionParts.PATCH, disable:bool=False, archive:bool=False):
	
	lay_main.go_button().Enabled = False
	lay_main.archive_selector().Enabled = False
	lay_main.version_selector().Enabled = False
	lay_main.status_tree().Clear()
		
	selected_items = project.GetMediaPool().GetSelectedClips() or []

	if not selected_items:

		logging.getLogger(__name__).info("No clips were selected.  Nothing to do.")
	
	# First just populate the tree
	for clip_item in selected_items:
		
		current_item_name = clip_item.GetName()
		current_item_type = itemtypes.ItemTypes.from_media_pool_item(clip_item)

		# Add as new thing
		tree_item = lay_main.get_new_tree_item()
		tree_item.Text[0] = ""
		tree_item.Text[1] = current_item_name
		tree_item.Text[2] = "Queued"

	for tree_idx, clip_item in enumerate(selected_items):
		
		tree_item = lay_main.status_tree().TopLevelItem(tree_idx)
		
		current_item_name = clip_item.GetName()
		current_item_type = itemtypes.ItemTypes.from_media_pool_item(clip_item)

		# Update
		tree_item.Text[0] = "⏳"
		tree_item.Text[1] = current_item_name
		tree_item.Text[2] = "Processing..."

		if not current_item_type is itemtypes.ItemTypes.TIMELINE:
		
			logging.getLogger(__name__).error("Skipping %s: Expected %s type, got %s", current_item_name, itemtypes.ItemTypes.TIMELINE, current_item_type)

			tree_item.Text[0] = "❌"
			tree_item.Text[1] = current_item_name
			tree_item.Text[2] = "Skipped"
			tree_item.Text[3] = f"Versioning is not supported for {current_item_type} types"

			continue

		current_timeline = versioning.get_timeline_by_name(current_item_name)

		if not current_timeline:
			
			logging.getLogger(__name__).error("Skipping %s: Could not find timeline in current project...", current_item_name)

			tree_item.Text[0] = "❌"
			tree_item.Text[1] = current_item_name
			tree_item.Text[2] = "Skipped"
			tree_item.Text[3] = "Could not find timeline in current project"

			continue
		
		try:
			versioned_up_timeline = versioning.version_up_reel_timeline(current_timeline, version_part)
		
		except Exception as e:
			
			logging.error("Skipping %s: %s", current_item_name, e)

			tree_item.Text[0] = "❌"
			tree_item.Text[1] = current_item_name
			tree_item.Text[2] = "Skipped"
			tree_item.Text[3] = str(e)

			continue
		


			#print(current_timeline.GetProperty("Disabled"))

		logging.getLogger(__name__).info("Successfully incremented %s to %s", current_item_name, str(versioned_up_timeline.GetName()))
		tree_item.Text[0] = "✅️"
		tree_item.Text[1] = current_item_name
		tree_item.Text[2] = "Versioned Up"
		tree_item.Text[3] = f"New version: {versioned_up_timeline.GetName()}"

		if archive:
			
			reel_number = versioning.PAT_REEL_NAME.match(current_item_name).group("reel_number")
			folder      = versioning.get_folder_by_path_elements(ARCHIVE_PATH.format(reel_number=reel_number).split("/"))

			if not project.GetMediaPool().MoveClips([clip_item], folder):
				
				logging.getLogger(__name__).error("Resolve was unable to move the timeline to the given folder")
				tree_item.Text[0] = "⚠️"
				tree_item.Text[1] = current_item_name
				#tree_item.Text[2] = current_item_name
				tree_item.Text[3] = f"New version: {versioned_up_timeline.GetName()}.  Unable to archive."

				continue
			
			tree_item.Text[0] = "✅️"
			tree_item.Text[1] = current_item_name
			tree_item.Text[2] = "Archived"
			tree_item.Text[3] = f"New version: {versioned_up_timeline.GetName()}.  Old version archived."

			logging.getLogger(__name__).info("%s archived to %s", current_item_name, str(folder.GetName()))

	lay_main.go_button().Enabled = True
	lay_main.archive_selector().Enabled = True
	lay_main.version_selector().Enabled = True

def on_go(event:dict):
	
	version_type = VERSION_TYPES_SELECTION[lay_main.version_selector().CurrentIndex]["type"]

	do_archive   = lay_main.archive_selector().Checked
	do_disable   = lay_main.disable_timeline_selector().Checked
	
	worker(version_type, disable=do_disable, archive=do_archive)

#	print(str(version_type), do_archive)

def main():

	lay_main = wnd_main.MainWindow(ui)

	win = dispatcher.AddWindow({
		"ID": MAIN_WINDOW_ID,
		"WindowTitle": "Mr. Version",
		"FixedSize": [700,200],
		"Events": {"Close": True},
	}, [lay_main.layout()])

	cmb_version = lay_main.version_selector()
	cmb_version.AddItems([v.get("name") for v in VERSION_TYPES_SELECTION])

	win.On[MAIN_WINDOW_ID].Close = on_close
	win.On["btn_go"].Clicked     = on_go

	win.Show()

#	worker()

	dispatcher.RunLoop()

