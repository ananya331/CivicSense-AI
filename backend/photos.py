from io import BytesIO

from fastapi import HTTPException
from PIL import Image, ImageOps

MAX_UPLOAD = 4 * 1024 * 1024


def clean_photo(raw: bytes, mime: str) -> bytes:
    formats = {"image/jpeg": "JPEG", "image/png": "PNG"}
    if mime not in formats:
        raise HTTPException(415, "Send JPEG or PNG")
    try:
        with Image.open(BytesIO(raw), formats=[formats[mime]]) as source:
            if source.width * source.height > 8_000_000 or getattr(
                source, "is_animated", False
            ):
                raise HTTPException(
                    422, "One still image up to eight megapixels required"
                )
            image = ImageOps.exif_transpose(source).convert("RGB")
            image.thumbnail((2048, 2048))
            image.info.clear()
            output = BytesIO()
            image.save(output, "JPEG", quality=87)
            return output.getvalue()
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        raise HTTPException(422, "Unreadable image or incorrect format") from None
