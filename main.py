from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from core.clone_voice import clone_voice
from core.conversation import run_conversation
from core.doctor import DoctorError, run_doctor
from core.enroll import enroll_voice
from core.exceptions import STTError, TTSError, VoiceError
from core.speak import speak_text
from core.stt_cmd import transcribe_file

app = typer.Typer(help="CLI for enrolling, cloning, and using ElevenLabs voices.")
console = Console()


@app.command()
def doctor() -> None:
    """Check that microphone, ElevenLabs API, and optional Ollama are ready."""

    try:
        report = run_doctor()
    except DoctorError as exc:
        console.print(f"[red]❌ Doctor failed:[/red] {exc}")
        raise typer.Exit(code=1)

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Check")
    table.add_column("Status")
    table.add_column("Detail")
    table.add_column("Fix")

    for check in report.checks:
        status = "[green]✅[/green]" if check.ok else "[red]❌[/red]"
        table.add_row(check.name, status, check.detail, check.fix or "-")

    console.print(table)

    if report.all_ok:
        console.print("[green]All checks passed.[/green]")
    else:
        console.print("[red]Some checks failed. See 'Fix' column above.[/red]")
        raise typer.Exit(code=1)


@app.command()
def enroll(
    voice: str = typer.Option(..., "--voice", help="Logical name for this voice."),
    seconds: float = typer.Option(45.0, "--seconds", help="Recording duration in seconds."),
    sr: int = typer.Option(16000, "--sr", help="Sample rate in Hz."),
    device: Optional[int] = typer.Option(
        None, "--device", help="Optional microphone device index (sounddevice)."
    ),
    lang: str = typer.Option("fr", "--lang", help="Language code for this voice."),
) -> None:
    """Record microphone audio into voices/{voice}/source.wav."""

    console.print(
        f"Recording [bold]{seconds:.1f}s[/bold] for voice "
        f"[bold cyan]{voice}[/bold cyan] at {sr} Hz..."
    )
    try:
        enroll_voice(
            voice_name=voice,
            seconds=seconds,
            sample_rate=sr,
            device=device,
            lang=lang,
        )
    except VoiceError as exc:
        console.print(f"[red]❌ Enroll failed:[/red] {exc}")
        raise typer.Exit(code=1)

    console.print(
        f"[green]✅ Enrolled voice[/green] [bold cyan]{voice}[/bold cyan] "
        f"into voices/{voice}/source.wav"
    )


@app.command()
def clone(
    voice: str = typer.Option(..., "--voice", help="Logical name of an enrolled voice."),
) -> None:
    """Create a cloned voice on ElevenLabs from an enrolled sample."""

    try:
        voice_id = clone_voice(voice_name=voice)
    except VoiceError as exc:
        console.print(f"[red]❌ Clone failed:[/red] {exc}")
        raise typer.Exit(code=1)

    console.print(
        "[green]✅ Cloned voice[/green] "
        f"[bold cyan]{voice}[/bold cyan]; "
        "voice_id stored in voices/{voice}/voice_id.txt"
    )


@app.command()
def speak(
    text: str = typer.Option(..., "--text", help="Text to synthesize."),
    voice: str = typer.Option(..., "--voice", help="Logical name of the cloned voice."),
    play: bool = typer.Option(
        False, "--play", help="If set, play the generated audio using afplay/aplay."
    ),
) -> None:
    """Generate speech using ElevenLabs for the given voice."""

    try:
        out_path = speak_text(voice_name=voice, text=text, play=play)
    except (VoiceError, TTSError) as exc:
        console.print(f"[red]❌ Speak failed:[/red] {exc}")
        raise typer.Exit(code=1)

    relative = Path(out_path).resolve()
    console.print(
        "[green]✅ Generated TTS audio[/green] "
        f"at [bold]{relative}[/bold]"
    )


@app.command(name="stt")
def stt_command(
    audio: str = typer.Option(..., "--audio", help="Path to a WAV file to transcribe."),
    no_write: bool = typer.Option(
        False,
        "--no-write",
        help="If set, do not persist transcript to out/stt/{timestamp}.txt.",
    ),
) -> None:
    """Transcribe a WAV file using ElevenLabs STT."""

    try:
        transcript = transcribe_file(audio_path=audio, write_output=not no_write)
    except STTError as exc:
        console.print(f"[red]❌ STT failed:[/red] {exc}")
        raise typer.Exit(code=1)

    console.print("[green]✅ Transcript:[/green]")
    console.print(transcript)


@app.command()
def converse(
    voice: str = typer.Option(..., "--voice", help="Logical name of the cloned voice."),
    llm_model: str = typer.Option(
        "gemini-2.5-flash-lite",
        "--llm-model",
        help="Gemini model name to use for replies (e.g. gemini-2.5-flash-lite).",
    ),
    duration: float = typer.Option(
        5.0, "--duration", help="Recording duration per turn in seconds (default: 5.0 for faster flow)."
    ),
    sr: int = typer.Option(16000, "--sr", help="Sample rate in Hz for mic capture."),
    prompt_prefix: str = typer.Option(
        "",
        "--prompt-prefix",
        help="Optional prefix prepended to user transcript before sending to LLM (default: empty for natural flow).",
    ),
) -> None:
    """Run a speech-to-speech loop with Gemini + ElevenLabs."""

    console.print(
        "Starting [bold]speech-to-speech[/bold] conversation.\n"
        f"Voice: [cyan]{voice}[/cyan], LLM model: [cyan]{llm_model}[/cyan]\n"
        "Press Ctrl-C to exit.\n"
    )

    try:
        run_conversation(
            voice_name=voice,
            llm_model=llm_model,
            duration_s=duration,
            sample_rate=sr,
            prompt_prefix=prompt_prefix,
        )
    except KeyboardInterrupt:
        console.print("\n[yellow]Conversation stopped by user.[/yellow]")
    except (VoiceError, STTError, TTSError) as exc:
        console.print(f"[red]❌ Converse failed:[/red] {exc}")
        raise typer.Exit(code=1)


def main() -> None:
    """Typer entry point."""

    app()


if __name__ == "__main__":
    main()


