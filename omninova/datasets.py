from typing import List
import os


def list_videos(folder: str) -> List[str]:
	return [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith((".mp4", ".mov", ".avi", ".mkv"))]
