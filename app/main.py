import argparse
from dotenv import load_dotenv
from app.pipeline.pipeline import create


def main():
    parser = argparse.ArgumentParser(prog="math-content-farm")
    sub = parser.add_subparsers(dest="command", required=True)
    command = sub.add_parser("create")
    command.add_argument("--content", choices=["sample", "reuleaux"], default="sample")
    command.add_argument("--no-voice", action="store_true")
    command.add_argument("--preview", action="store_true")
    command.add_argument("--debug", action="store_true")
    command.add_argument("--job-id")
    args = parser.parse_args()
    load_dotenv()
    paths = create(content=args.content, job_id=args.job_id, preview=args.preview, no_voice=args.no_voice, debug=args.debug)
    print(f"""JOB COMPLETE

Job: {paths.root}
Storyboard: {paths.storyboard}
Voice: {'disabled' if args.no_voice else paths.voice}
Raw render: {paths.raw_video}
Captions: {paths.captions}
Final: {paths.final_video}
Review frames: {paths.review_frames}""")


if __name__ == "__main__":
    main()
