import time
from deep_translator import MyMemoryTranslator


MAX_RETRIES = 3
RETRY_DELAYS = [1, 2]


class TranslationServiceError(Exception):
    """General translation service error."""
    pass


class TranslationRateLimitError(TranslationServiceError):
    """Raised when the translation API rate limit is reached."""
    pass


def is_rate_limit_error(message):

    rate_limit_keywords = [
        "too many requests",
        "429",
        "rate limit",
        "rate-limit",
        "quota exceeded",
        "request limit"
    ]

    message = message.lower()

    return any(
        keyword in message
        for keyword in rate_limit_keywords
    )


def is_temporary_error(message):

    temporary_keywords = [
        "timeout",
        "timed out",
        "connection",
        "network",
        "502",
        "503",
        "504",
        "temporarily unavailable",
        "server error"
    ]

    message = message.lower()

    return any(
        keyword in message
        for keyword in temporary_keywords
    )


def translate_text(text, source_language, target_language):

    if not text or not text.strip():
        raise TranslationServiceError(
            "Please enter some text to translate."
        )

    if not source_language or not target_language:
        raise TranslationServiceError(
            "Please select both source and target languages."
        )

    if source_language.lower() == target_language.lower():
        raise TranslationServiceError(
            "Source and target languages cannot be the same."
        )

    last_error = None

    for attempt in range(MAX_RETRIES):

        try:

            translator = MyMemoryTranslator(
                source=source_language.lower(),
                target=target_language.lower()
            )

            result = translator.translate(text.strip())

            if not result or not result.strip():
                raise TranslationServiceError(
                    "The translation service returned an empty result."
                )

            return result.strip()

        except Exception as error:

            last_error = error
            error_message = str(error)

            # Handle API rate limits separately.

            if is_rate_limit_error(error_message):

                raise TranslationRateLimitError(
                    "API rate limit reached. "
                    "Please wait a few minutes before trying again."
                ) from error

            # Retry temporary network and server errors.

            if is_temporary_error(error_message):

                if attempt < MAX_RETRIES - 1:

                    time.sleep(RETRY_DELAYS[attempt])
                    continue

                break

            # Do not retry permanent errors.

            raise TranslationServiceError(
                f"Translation failed: {error_message}"
            ) from error

    raise TranslationServiceError(
        "The translation service is temporarily unavailable. "
        "Please check your internet connection and try again."
    ) from last_error