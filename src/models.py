import asyncio
from io import BytesIO
from aiogram import Bot, F
from aiogram.types import Message
from faster_whisper import WhisperModel

model = WhisperModel("small", device="cpu", compute_type="int8")


def transcribe(buf: BytesIO) -> str:
    segments, _ = model.transcribe(buf, language="ru")
    return " ".join(s.text for s in segments).strip()


