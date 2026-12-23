import asyncio
from pathlib import Path
import subprocess
import edge_tts

VOICE = "en-US-ChristopherNeural"
RATE = "-15%"
OUT_DIR = Path("audio_beats")
OUT_DIR.mkdir(exist_ok=True)

BEATS = [
    (
        "00_origin",
        "In October 2022, developer Harrison Chase released LangChain as a small "
        "open-source Python side project. Five weeks later, ChatGPT launched—and "
        "almost overnight, developers needed a clean way to connect AI models to "
        "real apps and data. LangChain became that glue.",
    ),
    (
        "01_intro",
        "This is what LangChain looks like under the hood: a linear data pipeline "
        "built with the LangChain Expression Language, or LCEL. Here we're keeping "
        "it simple with three components—a prompt template, a language model like "
        "ChatGPT, Claude, or a local model in Ollama, and an output parser—though "
        "real-world chains can snap in as many extra steps as you need.",
    ),
    (
        "02_pipe_code",
        "Using the pipe operator, each step hands its output directly to the next "
        "step's input—like an assembly line, or a simple pipe in PowerShell or "
        "Linux—wiring all three into a single runnable chain.",
    ),
    (
        "03_packet",
        "When you call invoke with a dictionary, here topic set to pipes, that "
        "payload starts moving through the chain.",
    ),
    (
        "04_prompt",
        "First, the prompt template injects your variables and outputs a formatted "
        "ChatPromptValue.",
    ),
    (
        "05_llm",
        "That passes straight into your chosen model, which runs inference and "
        "returns an AIMessage.",
    ),
    (
        "06_parser",
        "Finally, the output parser validates and transforms that raw message into "
        "a clean string or structured Pydantic object, ready for the rest of your "
        "Python code.",
    ),
    (
        "07_terminal",
        "Instead of messy prose, your program gets a predictable, typed object "
        "right out of the pipe.",
    ),
    (
        "08_swap_model",
        "And because every piece shares the same Runnable interface, you can swap "
        "providers—from ChatGPT, to Claude, to a local Ollama model—without "
        "touching your prompt or your parser.",
    ),
    (
        "09_langgraph_hook",
        "But what happens when a model returns bad output and Pydantic raises a "
        "validation error? A straight pipe can't loop backward. To handle retries "
        "and state, you bend the arrow back using LangGraph—a companion framework "
        "built specifically for cyclic AI workflows.",
    ),
    (
        "10_outro",
        "In short, use LangChain LCEL for clean, linear pipes—and step up to "
        "LangGraph the moment your workflow needs loops, retries, or state. "
        "In the next video, we will build that retry loop in Python.",
    ),
]


def get_duration(mp3_path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(mp3_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(result.stdout.strip())


async def save_with_retry(
    text: str, voice: str, rate: str, out_file: Path, retries: int = 3
) -> None:
    for attempt in range(1, retries + 1):
        try:
            communicate = edge_tts.Communicate(text, voice, rate=rate)
            await communicate.save(str(out_file))
            return
        except edge_tts.exceptions.ConnectionClosedBeforeAudio:
            if attempt == retries:
                raise
            print(f"  retrying {out_file.name} (attempt {attempt + 1}/{retries})...")
            await asyncio.sleep(1.5 * attempt)


async def main() -> None:
    print(f"Generating {len(BEATS)} clips with {VOICE} ({RATE}) into ./{OUT_DIR}/\n")
    for name, text in BEATS:
        out_file = OUT_DIR / f"{name}.mp3"
        await save_with_retry(text, VOICE, RATE, out_file)
        dur = get_duration(out_file)
        print(f"{name}.mp3 -> {dur:.2f}s")
        await asyncio.sleep(0.5)

    concat_file = OUT_DIR / "concat.txt"
    with concat_file.open("w") as f:
        for name, _ in BEATS:
            f.write(f"file '{name}.mp3'\n")

    merged = OUT_DIR / "full_voiceover.mp3"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_file),
            "-c",
            "copy",
            str(merged),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    print(f"\nMerged track: {merged} ({get_duration(merged):.2f}s total)")


if __name__ == "__main__":
    asyncio.run(main())

