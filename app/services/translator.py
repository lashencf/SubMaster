"""Translation service using Argos Translate for local, offline text translation."""

from typing import List, Callable, Optional
from app.data_models.job_state import TranscriptionSegment
from app.utils.logger import logger
import os
from pathlib import Path

# Configure Argos Translate model directory
ARGOS_DIR = Path(__file__).parent.parent.parent / "ai_models" / "argos"
ARGOS_DIR.mkdir(parents=True, exist_ok=True)
os.environ["ARGOS_PACKAGES_DIR"] = str(ARGOS_DIR)

# Map display language names to ISO 639 codes used by argostranslate
# Based on Argos PM index (targets from English)
LANGUAGE_CODE_MAP = {
    "english": "en",
    "albanian": "sq", "arabic": "ar", "azerbaijani": "az", "basque": "eu", "bengali": "bn",
    "bulgarian": "bg", "catalan": "ca", "chinese": "zh", "chinese (traditional)": "zt",
    "czech": "cs", "danish": "da", "dutch": "nl", "esperanto": "eo", "estonian": "et",
    "finnish": "fi", "french": "fr", "galician": "gl", "german": "de", "greek": "el",
    "hebrew": "he", "hindi": "hi", "hungarian": "hu", "indonesian": "id", "irish": "ga",
    "italian": "it", "japanese": "ja", "korean": "ko", "kyrgyz": "ky", "latvian": "lv",
    "lithuanian": "lt", "malay": "ms", "norwegian": "nb", "persian": "fa", "polish": "pl",
    "portuguese": "pt", "portuguese (brazil)": "pb", "romanian": "ro", "russian": "ru",
    "slovak": "sk", "slovenian": "sl", "spanish": "es", "swahili": "sw", "swedish": "sv",
    "tagalog": "tl", "thai": "th", "turkish": "tr", "ukranian": "uk", "urdu": "ur",
    "vietnamese": "vi",
    "auto": None,
    "auto detect": None,
}

class TranslationError(Exception):
    """Exception raised when translation fails."""
    pass

class ArgosTranslatorService:
    """Translates text segments to a target language using Argos Translate."""

    @staticmethod
    def resolve_language_code(language_display: str) -> Optional[str]:
        """Resolve a display language name to its ISO code."""
        return LANGUAGE_CODE_MAP.get(language_display.strip().lower())

    @staticmethod
    def install_package_if_needed(
        to_code: str, 
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> bool:
        """
        Check if the 'en' -> 'to_code' translation package is installed.
        If not, download and install it on the fly.
        """
        if to_code == "en":
            return True

        try:
            import argostranslate.package
            import argostranslate.translate
            import argostranslate.utils
        except ImportError:
            raise TranslationError("argostranslate is not installed. Please run pip install argostranslate.")

        from_code = "en"
        installed_packages = argostranslate.package.get_installed_packages()
        
        # Check if we already have a package that translates from_code to to_code
        has_package = any(
            pkg.from_code == from_code and pkg.to_code == to_code
            for pkg in installed_packages
        )

        if has_package:
            logger.info(f"Argos Translate package for {from_code} -> {to_code} is already installed.")
            return True

        # Need to install
        if progress_callback:
            progress_callback(90.0, f"Downloading translation package ({from_code} -> {to_code}). This happens once...")
            
        logger.info(f"Downloading and installing Argos Translate package for {from_code} -> {to_code}...")
        
        argostranslate.package.update_package_index()
        available_packages = argostranslate.package.get_available_packages()

        # Find the specific package
        package_to_install = next(
            filter(
                lambda x: x.from_code == from_code and x.to_code == to_code,
                available_packages
            ),
            None
        )

        if not package_to_install:
            logger.error(f"No translation package found for {from_code} -> {to_code}")
            raise TranslationError(f"Language pair {from_code} -> {to_code} is not supported by Argos Translate.")

        try:
            download_path = package_to_install.download()
            argostranslate.package.install_from_path(download_path)
            logger.info(f"Successfully installed package: {from_code} -> {to_code}")
            return True
        except Exception as e:
            logger.error(f"Failed to install package {from_code} -> {to_code}: {e}")
            raise TranslationError(f"Failed to download translation models: {e}")

    @staticmethod
    def translate_segments(
        segments: List[TranscriptionSegment],
        output_language: str,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> List[TranscriptionSegment]:
        """
        Translate segments from English to the target language.
        Assumes segments are already in English (usually via Whisper's translate task).
        """
        if not segments:
            return segments

        to_code = ArgosTranslatorService.resolve_language_code(output_language)
        if not to_code or to_code == "en":
            return segments

        if progress_callback:
            progress_callback(92.0, f"Translating subtitles to {output_language.title()}...")

        logger.info(f"Translating {len(segments)} segments to '{output_language}' ({to_code}) via Argos Translate...")
        
        try:
            import argostranslate.translate
            
            result = []
            for i, seg in enumerate(segments):
                text = seg.text.strip()
                if not text:
                    result.append(TranscriptionSegment(start=seg.start, end=seg.end, text=""))
                    continue
                
                translated_text = argostranslate.translate.translate(text, "en", to_code)
                result.append(TranscriptionSegment(
                    start=seg.start, 
                    end=seg.end, 
                    text=translated_text if translated_text else text
                ))
            
            logger.info("Local translation complete.")
            return result

        except Exception as e:
            logger.error(f"Argos translation failed: {e}")
            raise TranslationError(f"Failed to translate to '{output_language}': {str(e)}")
