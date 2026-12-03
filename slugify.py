import re
import unicodedata


def slugify(text, max_len=0):
    """Convert text to a URL-friendly slug.

    Args:
        text: Input string to slugify.
        max_len: Maximum length of the slug. 0 means unlimited.
                 Truncation never leaves a trailing hyphen.

    Returns:
        A lowercase ASCII slug with hyphens as separators.
    """
    # Normalize unicode and transliterate (remove combining marks)
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    text = text.lower()

    # Replace runs of non-alphanumeric characters with a single hyphen
    text = re.sub(r'[^a-z0-9]+', '-', text)

    # Strip leading/trailing hyphens
    text = text.strip('-')

    # Truncate if needed, ensuring no trailing hyphen
    if max_len > 0 and len(text) > max_len:
        text = text[:max_len].rstrip('-')

    return text
