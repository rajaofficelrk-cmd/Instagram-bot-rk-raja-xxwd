# Stylish unicode fonts

_BOLD = {}
_ITALIC = {}
_SCRIPT = {}

def _mkmaps():
    # Bold (serif bold)
    lower = "abcdefghijklmnopqrstuvwxyz"
    upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    digits = "0123456789"
    bold_lower = "𝐚𝐛𝐜𝐝𝐞𝐟𝐠𝐡𝐢𝐣𝐤𝐥𝐦𝐧𝐨𝐩𝐪𝐫𝐬𝐭𝐮𝐯𝐰𝐱𝐲𝐳"
    bold_upper = "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙"
    bold_digits = "𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗"
    for a, b in zip(lower, bold_lower): _BOLD[ord(a)] = b
    for a, b in zip(upper, bold_upper): _BOLD[ord(a)] = b
    for a, b in zip(digits, bold_digits): _BOLD[ord(a)] = b

    italic_lower = "𝘢𝘣𝘤𝘥𝘦𝘧𝘨𝘩𝘪𝘫𝘬𝘭𝘮𝘯𝘰𝘱𝘲𝘳𝘴𝘵𝘶𝘷𝘸𝘹𝘺𝘻"
    italic_upper = "𝘈𝘉𝘊𝘋𝘌𝘍𝘎𝘏𝘐𝘑𝘒𝘓𝘔𝘕𝘖𝘗𝘘𝘙𝘚𝘛𝘜𝘝𝘞𝘟𝘠𝘡"
    for a, b in zip(lower, italic_lower): _ITALIC[ord(a)] = b
    for a, b in zip(upper, italic_upper): _ITALIC[ord(a)] = b

    script_lower = "𝓪𝓫𝓬𝓭𝓮𝓯𝓰𝓱𝓲𝓳𝓴𝓵𝓶𝓷𝓸𝓹𝓺𝓻𝓼𝓽𝓾𝓿𝔀𝔁𝔂𝔃"
    script_upper = "𝓐𝓑𝓒𝓓𝓔𝓕𝓖𝓗𝓘𝓙𝓚𝓛𝓜𝓝𝓞𝓟𝓠𝓡𝓢𝓣𝓤𝓥𝓦𝓧𝓨𝓩"
    for a, b in zip(lower, script_lower): _SCRIPT[ord(a)] = b
    for a, b in zip(upper, script_upper): _SCRIPT[ord(a)] = b

_mkmaps()


def bold(text: str) -> str:
    return text.translate(_BOLD)


def italic(text: str) -> str:
    return text.translate(_ITALIC)


def script(text: str) -> str:
    return text.translate(_SCRIPT)


def escape_md(s: str) -> str:
    return (s or "").replace("_", "\\_").replace("*", "\\*").replace("`", "\\`").replace("[", "\\[")
