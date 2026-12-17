import io
import os

import ollama
from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import ExifTags, Image, ImageOps
from pydantic import BaseModel, ValidationError

MODEL = os.getenv("VISION_MODEL", "gemma4")
MAX_BYTES = 15 * 1024 * 1024
EXIF_KEYS = {"Make", "Model", "LensModel", "DateTimeOriginal", "ExposureTime",
             "FNumber", "ISOSpeedRatings", "FocalLength"}  # GPS is left out on purpose

PROMPT = """You are a meticulous photo analyst. Inspect the whole image: foreground,
middle, background, corners and edges. Answer in JSON.
- subjects: every person, animal, plant and flower (give the species if you can)
- objects: every other item
For each, describe colour, material, position, size and condition.
- composition: framing, placement, balance, leading lines, depth
- photographic_style: genre, treatment, colour grading
- lighting: source, direction, hardness, shadows
- camera_view: angle, distance, focus, depth of field
- visible_text: all readable text, copied exactly
- minor_details: small things such as reflections, textures, marks and blemishes
Report only what is visible and say "possibly" when unsure.
Do not name real people from their appearance."""


class Item(BaseModel):
    name: str
    details: str


class Analysis(BaseModel):
    title: str
    summary: str
    subjects: list[Item]
    objects: list[Item]
    background: str
    composition: str
    photographic_style: str
    lighting: str
    camera_view: str
    colors: list[str]
    mood: str
    visible_text: list[str]
    minor_details: list[str]


app = FastAPI(title="Image analyzer")


def prepare(data: bytes):
    """Check the image, turn it upright and collect its file and camera data."""
    try:
        img = Image.open(io.BytesIO(data))
        info = {"Format": img.format}
        exif = img.getexif()
        tags = {**exif, **exif.get_ifd(0x8769)}
        upright = ImageOps.exif_transpose(img).convert("RGB")
    except (OSError, Image.DecompressionBombError):
        raise HTTPException(400, "That file isn't a readable image.")
    info["Size"] = f"{upright.width} x {upright.height} px"
    for tag, value in tags.items():
        if ExifTags.TAGS.get(tag) in EXIF_KEYS:
            info[ExifTags.TAGS[tag]] = str(value)
    buffer = io.BytesIO()
    upright.save(buffer, "JPEG", quality=95)
    return buffer.getvalue(), info


@app.post("/api/analyze")
def analyze(file: UploadFile = File(...)):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The image must be under 15 MB.")
    image, info = prepare(data)
    try:
        response = ollama.chat(
            model=MODEL,
            messages=[{"role": "user", "content": PROMPT, "images": [image]}],
            format=Analysis.model_json_schema(),
            options={"temperature": 0, "num_ctx": 8192},  # room for a long report
        )
        result = Analysis.model_validate_json(response.message.content)
    except ConnectionError:
        raise HTTPException(503, "Ollama isn't running. Start it and try again.")
    except ollama.ResponseError as e:
        raise HTTPException(502, f"Ollama error: {e.error}")
    except ValidationError:
        raise HTTPException(502, "The model returned an incomplete answer. Try again.")
    return {**result.model_dump(), "file_info": info}
