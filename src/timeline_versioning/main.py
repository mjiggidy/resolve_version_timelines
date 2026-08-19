import logging
from resolvecommon import versioning, itemtypes
from resolvecommon.session import bmd, fusion, resolve

from .status import ItemStatus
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
	logging.getLogger(__name__).critical("Could not connect to project: %s", str(e), exc_info=True)
	raise e

win_main = wnd_main.MainWindow(ui)

def worker(version_part=versioning.VersionParts.PATCH, disable:bool=False, archive:bool=False):
	
	win_main.set_controls_enabled(False)
	win_main.status_tree().Clear()
		
	selected_items = project.GetMediaPool().GetSelectedClips() or []

	if not selected_items:

		logging.getLogger(__name__).info("No clips were selected.  Nothing to do.")
	
	# First just populate the tree
	for clip_item in selected_items:
		
		win_main.add_item(clip_item)

	for clip_item in selected_items:
		
		win_main.set_item_status(clip_item, ItemStatus.PROCESSING)

		current_item_type = itemtypes.ItemTypes.from_media_pool_item(clip_item)
		if not current_item_type is itemtypes.ItemTypes.TIMELINE:
		
			logging.getLogger(__name__).error("Skipping %s: Expected %s type, got %s", str(clip_item.GetName()), itemtypes.ItemTypes.TIMELINE, current_item_type)
			win_main.set_item_status(clip_item, ItemStatus.SKIPPED, f"Versioning is not supported for {current_item_type} types")
			continue

		current_timeline = clip_item.GetTimeline()

		if not current_timeline:
			
			logging.getLogger(__name__).error("Skipping %s: Could not find timeline in current project...", str(clip_item.GetName()))
			win_main.set_item_status(clip_item, ItemStatus.SKIPPED, f"Could no longer find this timeline in the current project")
			continue
		
		try:
			versioned_up_timeline = versioning.version_up_reel_timeline(current_timeline, version_part)
		
		except Exception as e:
			
			logging.error("Skipping %s: %s", clip_item.GetName(), exc_info=True)
			win_main.set_item_status(clip_item, ItemStatus.SKIPPED, str(e))
			continue

		logging.getLogger(__name__).info("Successfully incremented %s to %s", clip_item.GetName(), str(versioned_up_timeline.GetName()))
		win_main.set_item_status(clip_item, ItemStatus.VERSIONED_UP, f"New version: {versioned_up_timeline.GetName()}")

		if archive:
			
			reel_number = versioning.PAT_REEL_NAME.match(clip_item.GetName()).group("reel_number")
			folder      = versioning.get_folder_by_path_elements(ARCHIVE_PATH.format(reel_number=reel_number).split("/"))

			if not project.GetMediaPool().MoveClips([clip_item], folder):
				
				logging.getLogger(__name__).error("%s: Resolve was unable to move the timeline to the given folder", clip_item.GetName())
				win_main.set_item_status(clip_item, ItemStatus.NOT_ARCHIVED, f"New version: {versioned_up_timeline.GetName()}.  Unable to archive.")
				continue
			
			win_main.set_item_status(clip_item, ItemStatus.ARCHIVED, f"New version: {versioned_up_timeline.GetName()}.  Old version archived.")

			logging.getLogger(__name__).info("%s archived to %s", str(clip_item.GetName()), str(folder.GetName()))

	win_main.set_controls_enabled(True)

def on_go(event:dict):
	
	version_type = VERSION_TYPES_SELECTION[win_main.version_selector().CurrentIndex]["type"]

	do_archive   = win_main.archive_selector().Checked
	do_disable   = win_main.disable_timeline_selector().Checked
	
	worker(version_type, disable=do_disable, archive=do_archive)

#	print(str(version_type), do_archive)

def main():



	win = dispatcher.AddWindow({
		"ID": MAIN_WINDOW_ID,
		"WindowTitle": "Mr. Version",
		"FixedSize": [700,200],
		"Events": {"Close": True},
	}, [win_main.layout()])

	cmb_version = win_main.version_selector()
	cmb_version.AddItems([v.get("name") for v in VERSION_TYPES_SELECTION])

	win.On[MAIN_WINDOW_ID].Close = on_close
	win.On["btn_go"].Clicked     = on_go

	win.Show()

#	worker()

	dispatcher.RunLoop()

