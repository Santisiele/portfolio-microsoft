import unicodedata

LEGAL_FORMS = {
    "SOCIEDAD ANONIMA": "SA",
    "SOCIEDAD DE RESPONSABILIDAD LIMITADA": "SRL",
}


def _without_accents(text):
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(char for char in decomposed if unicodedata.category(char) != "Mn")


def _join_initials(words):
    initials = []
    result = []
    for word in words:
        if len(word) == 1 and word.isalpha():
            initials.append(word)
            continue
        if initials:
            result.append("".join(initials))
            initials = []
        result.append(word)
    if initials:
        result.append("".join(initials))
    return result


def normalize_name(value):
    text = _without_accents(str(value or "")).upper()
    for char in ".,-_/":
        text = text.replace(char, " ")
    text = " ".join(text.split())
    for long_form, short_form in LEGAL_FORMS.items():
        text = text.replace(long_form, short_form)
    return " ".join(_join_initials(text.split(" "))) if text else ""
