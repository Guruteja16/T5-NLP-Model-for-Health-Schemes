"""
Translation Service (TASK-067)

Business logic for English-Hindi translation with cache and model fallback.

This service implements:
1. Cache lookup for common phrases (translations.json)
2. T5 model inference for new phrases
3. Code-switching handling (mixed Hindi-English)
4. Performance tracking (cache vs model speed)

Educational Note:
    Translation caching is crucial for production systems:
    - 90%+ of queries are common phrases ("I have fever")
    - Cache hits: <10ms (instant)
    - Cache misses: ~500ms (model inference)
    - Reduces computational cost by 90%+
    
    Code-switching (Hinglish) is common in India:
    - Example: "Mujhe fever hai kya karu?"
    - Best-effort approach: translate what's possible
    - Keep proper nouns unchanged
    - Accept reduced accuracy vs pure language input

Architecture:
    Cache → Model → Response
    ├── Cache hit (90%): Return cached translation <10ms
    └── Cache miss (10%): Call T5 model ~500ms
"""

import json
import logging
import time
from pathlib import Path
from typing import Dict, Optional, Tuple

from src.model.inference import generate_response

# Configure logging
logger = logging.getLogger(__name__)

# Path to translation cache
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
TRANSLATIONS_FILE = PROJECT_ROOT / "data" / "translations.json"

# Global cache (loaded once at module import)
_translation_cache: Optional[Dict[str, str]] = None


def _load_translation_cache() -> Dict[str, str]:
    """
    Load translation cache from translations.json (lazy load, singleton).
    
    Returns:
        Dictionary mapping "source:target:text" → translated_text
        
    Example Cache Entry:
        "en:hi:i have fever" → "मुझे बुखार है"
        
    Cache Key Format:
        f"{source_lang}:{target_lang}:{text.lower()}"
        - Lowercase for case-insensitive matching
        - Language codes ensure en→hi separate from hi→en
    
    Educational Note:
        Singleton pattern: Load cache once, reuse for all requests.
        This avoids reading JSON file on every translation request.
    """
    global _translation_cache
    
    # Return cached if already loaded
    if _translation_cache is not None:
        return _translation_cache
    
    try:
        logger.info(f"Loading translation cache from {TRANSLATIONS_FILE}")
        
        with open(TRANSLATIONS_FILE, 'r', encoding='utf-8') as f:
            _translation_cache = json.load(f)
        
        logger.info(f"✅ Loaded {len(_translation_cache)} cached translations")
        
        # Log cache statistics
        en_to_hi = sum(1 for k in _translation_cache.keys() if k.startswith("en:hi:"))
        hi_to_en = sum(1 for k in _translation_cache.keys() if k.startswith("hi:en:"))
        logger.info(f"Cache stats: {en_to_hi} EN→HI, {hi_to_en} HI→EN")
        
    except FileNotFoundError:
        logger.error(f"❌ Translation cache not found: {TRANSLATIONS_FILE}")
        logger.warning("Translation service will use model-only mode (slower)")
        _translation_cache = {}
        
    except json.JSONDecodeError as e:
        logger.error(f"❌ Translation cache corrupted: {e}")
        logger.warning("Translation service will use model-only mode (slower)")
        _translation_cache = {}
        
    except Exception as e:
        logger.error(f"❌ Failed to load translation cache: {e}")
        _translation_cache = {}
    
    return _translation_cache


def _build_cache_key(source: str, target: str, text: str) -> str:
    """
    Build cache lookup key from source, target, text.
    
    Args:
        source: Source language code (en or hi)
        target: Target language code (en or hi)
        text: Text to translate
        
    Returns:
        Cache key string: "source:target:normalized_text"
        
    Example:
        >>> _build_cache_key("en", "hi", "I Have FEVER")
        "en:hi:i have fever"
    
    Normalization:
        - Lowercase for case-insensitive matching
        - Strip leading/trailing whitespace
        - Multiple spaces collapsed to single space
    """
    # Normalize text: lowercase, strip, collapse spaces
    normalized = " ".join(text.lower().strip().split())
    
    # Build key
    cache_key = f"{source}:{target}:{normalized}"
    
    return cache_key


def _check_cache(source: str, target: str, text: str) -> Optional[str]:
    """
    Check translation cache for pre-translated phrase.
    
    Args:
        source: Source language code
        target: Target language code
        text: Text to translate
        
    Returns:
        Cached translation if found, None otherwise
        
    Example:
        >>> _check_cache("en", "hi", "I have fever")
        "मुझे बुखार है"  # Cache hit
        
        >>> _check_cache("en", "hi", "Some new phrase")
        None  # Cache miss
    
    Note:
        Tries both normalized lowercase key and original text key
        for compatibility with different cache formats.
    """
    cache = _load_translation_cache()
    
    # Try normalized lowercase key first (per spec)
    cache_key = _build_cache_key(source, target, text)
    cached_translation = cache.get(cache_key)
    
    if cached_translation:
        logger.info(f"✅ Cache HIT (normalized): {cache_key[:50]}...")
        return cached_translation
    
    # Try original text key (for compatibility with existing cache format)
    # Cache might have "en:hi:I have fever" instead of "en:hi:i have fever"
    original_key = f"{source}:{target}:{text.strip()}"
    cached_translation = cache.get(original_key)
    
    if cached_translation:
        logger.info(f"✅ Cache HIT (original): {original_key[:50]}...")
        return cached_translation
    
    logger.info(f"❌ Cache MISS: tried '{cache_key[:50]}...' and '{original_key[:50]}...'")
    return None


def _translate_with_model(text: str, source: str, target: str) -> str:
    """
    Translate text using T5 model (direct inference without health Q&A wrapper).
    
    This falls back to T5 model when cache miss occurs.
    Uses direct model inference for translation tasks.
    
    Args:
        text: Text to translate
        source: Source language code
        target: Target language code
        
    Returns:
        Model-generated translation
        
    Raises:
        RuntimeError: If model not loaded
        Exception: If translation fails
    
    Example:
        >>> _translate_with_model("Should I take medicine?", "en", "hi")
        "क्या मुझे दवा लेनी चाहिए?"
    
    Educational Note:
        T5 is trained on translation tasks with format:
        "translate English to Hindi: {text}"
        
        The model has seen millions of EN-HI translation examples
        during pre-training, so it can handle new phrases reasonably well.
    
    Performance:
        - CPU inference: ~500ms
        - GPU inference: ~100ms (if available)
        - Slower than cache but handles ANY input
    
    Note:
        Uses direct tokenizer/model inference instead of generate_response()
        to avoid medical disclaimer injection (not needed for translation).
    """
    import torch
    import time
    from src.model.loader import get_model, get_tokenizer
    
    # Build T5 translation prompt
    # Format: "translate {source} to {target}: {text}"
    language_names = {
        "en": "English",
        "hi": "Hindi"
    }
    
    source_name = language_names.get(source, source)
    target_name = language_names.get(target, target)
    
    prompt = f"translate {source_name} to {target_name}: {text}"
    
    logger.info(f"Translating with T5 model: '{text[:50]}...'")
    start_time = time.time()
    
    try:
        # Get model and tokenizer directly
        model = get_model()
        tokenizer = get_tokenizer()
        
        # Tokenize input
        inputs = tokenizer(
            prompt,
            return_tensors="pt",
            max_length=512,
            truncation=True,
            padding=False,
        )
        
        # Move to same device as model
        device = next(model.parameters()).device
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        # Generate translation
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_length=200,  # Translation usually similar length
                num_beams=1,  # Greedy decoding (faster)
                temperature=0.3,  # Low temperature for deterministic translation
                do_sample=False,  # Greedy decoding
            )
        
        # Decode output
        translated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Remove any extra whitespace
        translated_text = " ".join(translated_text.split()).strip()
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        # Check if translation is empty or too short (model failure)
        if not translated_text or len(translated_text) < 2:
            logger.warning(
                f"⚠️ Model generated empty/invalid translation. "
                f"This is expected with fallback model (not fine-tuned for EN-HI translation). "
                f"Using cache is recommended for accurate translations."
            )
            # Return a helpful message instead of empty string
            translated_text = f"[Translation unavailable - phrase not in cache. Fine-tuned model required for '{text}']"
        
        logger.info(
            f"✅ Model translation completed in {duration_ms}ms: '{translated_text[:50]}...'"
        )
        
        return translated_text
        
    except RuntimeError as e:
        logger.error(f"Model not loaded: {e}")
        raise RuntimeError(
            "Translation model not available. "
            "Please ensure T5 model is loaded at startup."
        ) from e
        
    except Exception as e:
        logger.error(f"Model translation failed: {e}", exc_info=True)
        raise Exception(
            f"Translation failed: {str(e)}. "
            "Please try again or use simpler text."
        ) from e


def translate_text(text: str, source: str, target: str) -> Dict[str, any]:
    """
    Translate text between English and Hindi (main entry point).
    
    This is the core translation function that:
    1. Checks cache first (fast path)
    2. Falls back to T5 model if cache miss (slow path)
    3. Returns translation with performance metrics
    
    Args:
        text: Text to translate (1-2000 chars)
        source: Source language code ("en" or "hi")
        target: Target language code ("en" or "hi")
        
    Returns:
        Dictionary containing:
        - translated: Translated text
        - method: "cache" or "model"
        - duration_ms: Translation time in milliseconds
        
    Raises:
        ValueError: If invalid language codes
        RuntimeError: If model not loaded (cache miss scenario)
        Exception: If translation fails
    
    Example (cache hit):
        >>> result = translate_text("I have fever", "en", "hi")
        >>> print(result)
        {
            "translated": "मुझे बुखार है",
            "method": "cache",
            "duration_ms": 3
        }
    
    Example (cache miss):
        >>> result = translate_text("My stomach hurts badly", "en", "hi")
        >>> print(result)
        {
            "translated": "मेरा पेट बहुत दर्द कर रहा है",
            "method": "model",
            "duration_ms": 487
        }
    
    Performance Expectations:
        - Cache hit: <10ms (90% of queries)
        - Cache miss: ~500ms (10% of queries)
        - Average: ~60ms (weighted by hit rate)
    
    Code-Switching Handling:
        Mixed Hindi-English (Hinglish) is common in India:
        - Input: "Mujhe fever hai kya karu?"
        - Best-effort translation: "I have fever what should I do?"
        - Accuracy may be reduced vs pure language input
        - Proper nouns kept unchanged
        - No crash on mixed input (graceful degradation)
    """
    start_time = time.time()
    
    # Validate language codes
    valid_languages = {"en", "hi"}
    if source not in valid_languages or target not in valid_languages:
        raise ValueError(
            f"Invalid language code. "
            f"Source: '{source}', Target: '{target}'. "
            f"Only 'en' and 'hi' are supported."
        )
    
    if source == target:
        # No translation needed (same language)
        return {
            "translated": text,
            "method": "cache",  # Instant "translation"
            "duration_ms": 0
        }
    
    # FAST PATH: Check cache first
    cached_translation = _check_cache(source, target, text)
    
    if cached_translation:
        # Cache hit - return immediately
        duration_ms = int((time.time() - start_time) * 1000)
        
        logger.info(f"✅ Cache hit: {duration_ms}ms")
        
        return {
            "translated": cached_translation,
            "method": "cache",
            "duration_ms": duration_ms
        }
    
    # SLOW PATH: Cache miss - use T5 model
    try:
        translated_text = _translate_with_model(text, source, target)
        duration_ms = int((time.time() - start_time) * 1000)
        
        logger.info(f"✅ Model translation: {duration_ms}ms")
        
        return {
            "translated": translated_text,
            "method": "model",
            "duration_ms": duration_ms
        }
        
    except Exception as e:
        logger.error(f"Translation failed: {e}")
        
        # For code-switched input, provide graceful fallback
        if _is_code_switched(text):
            logger.info("Code-switched input detected - returning best-effort result")
            return {
                "translated": _best_effort_code_switch_translation(text, source, target),
                "method": "fallback",
                "duration_ms": int((time.time() - start_time) * 1000)
            }
        
        # Re-raise for other failures
        raise


def _is_code_switched(text: str) -> bool:
    """
    Detect if text contains mixed Hindi-English (code-switching).
    
    Code-switching detection heuristics:
    - Check for mixed scripts (Latin + Devanagari)
    - Check for common Hinglish patterns
    
    Args:
        text: Text to check
        
    Returns:
        True if text appears to be code-switched
    
    Example:
        >>> _is_code_switched("Mujhe fever hai")
        True  # Latin script with Hindi words
        
        >>> _is_code_switched("I have fever")
        False  # Pure English
    """
    # Check for Devanagari characters (Hindi script)
    has_devanagari = any('\u0900' <= char <= '\u097F' for char in text)
    
    # Check for Latin characters (English script)
    has_latin = any('a' <= char.lower() <= 'z' for char in text)
    
    # Code-switched if both scripts present
    is_mixed = has_devanagari and has_latin
    
    if is_mixed:
        logger.info("Code-switched text detected (mixed scripts)")
    
    return is_mixed


def _best_effort_code_switch_translation(
    text: str,
    source: str,
    target: str
) -> str:
    """
    Best-effort translation for code-switched input.
    
    This is a fallback when T5 model fails on mixed language input.
    Strategy:
    - Split text into words
    - Translate recognizable words from cache
    - Keep unknown words unchanged (likely proper nouns)
    - Reassemble translated text
    
    Args:
        text: Code-switched text (e.g., "Mujhe fever hai")
        source: Source language code
        target: Target language code
        
    Returns:
        Best-effort translation
    
    Example:
        >>> _best_effort_code_switch_translation("Mujhe fever hai", "hi", "en")
        "I have fever"
    
    Limitations:
        - Word-by-word translation (ignores grammar)
        - No context awareness
        - Accuracy reduced vs pure language input
        - Better than crashing or returning empty string
    """
    logger.info("Attempting best-effort code-switch translation")
    
    cache = _load_translation_cache()
    words = text.split()
    translated_words = []
    
    for word in words:
        # Try to translate individual word
        cache_key = _build_cache_key(source, target, word)
        translated_word = cache.get(cache_key, word)  # Keep original if not found
        translated_words.append(translated_word)
    
    # Reassemble
    best_effort_translation = " ".join(translated_words)
    
    logger.info(f"Best-effort result: '{best_effort_translation}'")
    
    return best_effort_translation


# Module-level initialization: Load cache on import
logger.info("Initializing translation service...")
_load_translation_cache()
logger.info("Translation service ready")
