import argparse
import json
from omninova.pipeline import analyze_video


def main():
	p = argparse.ArgumentParser()
	p.add_argument("video", help="Path to video")
	p.add_argument("--max_frames", type=int, default=120)
	p.add_argument("--out", default="analysis.json")
	args = p.parse_args()
	res = analyze_video(args.video, max_frames=args.max_frames)
	with open(args.out, 'w', encoding='utf-8') as f:
		json.dump(res, f, indent=2)
	print(f"Saved {args.out}")


if __name__ == "__main__":
	main()
