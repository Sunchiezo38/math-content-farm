import argparse
from dotenv import load_dotenv
from app.pipeline.pipeline import create
from app.lectures.runner import render_block


def main():
    parser = argparse.ArgumentParser(prog="math-content-farm")
    sub = parser.add_subparsers(dest="command", required=True)
    command = sub.add_parser("create")
    command.add_argument("--content", choices=["sample", "reuleaux"], default="sample")
    command.add_argument("--no-voice", action="store_true")
    command.add_argument("--preview", action="store_true")
    command.add_argument("--debug", action="store_true")
    command.add_argument("--job-id")
    lecture = sub.add_parser("lecture", help="render independent long-form lecture blocks")
    lecture_sub = lecture.add_subparsers(dest="lecture_command", required=True)
    render_block_command = lecture_sub.add_parser("render-block", help="render one block without rebuilding a lesson")
    render_block_command.add_argument("--lesson", required=True)
    render_block_command.add_argument("--block", required=True)
    quality = render_block_command.add_mutually_exclusive_group()
    quality.add_argument("--preview", action="store_true")
    quality.add_argument("--final", action="store_true", help="render 1920x1080 at 60 FPS (the default)")
    args = parser.parse_args()
    load_dotenv()
    if args.command == "lecture":
        if args.lecture_command == "render-block":
            result = render_block(lesson_id=args.lesson, block_id=args.block, preview=args.preview)
            print(f"BLOCK COMPLETE\nBlock: {args.block}\nRender: {result}")
        return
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
