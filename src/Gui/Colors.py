# ——— ANSI color & style codes ———
RESET = "\033[0m"

# regular
BLACK = "\033[30m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
WHITE = "\033[37m"
ORANGE = "\033[38;2;255;165;0m"
MUTED_ORANGE = "\033[38;2;205;133;63m"
BROWN = "\033[38;2;165;105;55m"
VIOLET = "\033[38;2;138;43;226m"
TURQUOISE = "\033[38;2;64;224;208m"
PASTEL_GREEN_WHITE = "\033[38;2;210;255;220m"
PASTEL_YELLOW = "\033[38;2;255;255;210m"

# bright/high-intensity
BRIGHT_BLACK = "\033[90m"
BRIGHT_RED = "\033[91m"
BRIGHT_GREEN = "\033[92m"
BRIGHT_YELLOW = "\033[93m"
BRIGHT_BLUE = "\033[94m"
BRIGHT_MAGENTA = "\033[95m"
BRIGHT_CYAN = "\033[96m"
BRIGHT_WHITE = "\033[97m"
BRIGHT_ORANGE = "\033[38;2;255;200;0m"
BRIGHT_BROWN = "\033[38;2;205;150;95m"
LIGHT_GRAY = "\033[38;5;252m"

# Flow overview marker backgrounds and status colors
FLOW_STATUS_COLORS = {
    "✓ scheduled": "\033[38;5;34m",
    "? conditional": "\033[38;5;114m",
    "– off": "\033[38;5;250m",
}
# Selected entry in the flow editor: black on pastel yellow, unlike any step marker
FLOW_SELECTION = "\033[30;48;2;255;240;170m"
# The chat and flow commands in the prompt texts
CHAT_COMMAND = "\033[38;2;110;170;255m"
FLOW_COMMAND = "\033[38;2;120;200;120m"
# Choices in pickers and editors
CHOICE_CURRENT = ORANGE
CHOICE_DEFAULT = TURQUOISE
FLOW_MARKER_BACKGROUNDS = {
    "query": "\033[48;5;153;30m",
    "gate": "\033[48;5;210;30m",
    "vector": "\033[48;5;114;30m",
    "indexed": "\033[48;5;116;30m",
    "bm25": "\033[48;5;173;30m",
    "hyde": "\033[48;5;141;30m",
    "web": "\033[48;5;179;30m",
    "fusion": "\033[48;5;215;30m",
    "assembly": "\033[48;5;180;30m",
    "dedup": "\033[48;5;150;30m",
    "rerank": "\033[48;5;183;30m",
    "selection": "\033[48;5;221;30m",
    "context": "\033[48;5;110;30m",
    "confidence": "\033[48;5;212;30m",
    "answer": "\033[48;5;176;30m",
}

# text styles
BOLD = "\033[1m"
DIM = "\033[2m"
UNDERLINE = "\033[4m"
REVERSED = "\033[7m"


# LLM answer block colors
ANSWER_BG = "\033[48;5;238m"  # dark gray background (256-color)
ANSWER_FG = "\033[38;5;252m"  # light gray text (256-color)

# Visual-marker highlight colours (mark_text=True)
MARKED_DOCS_HIGHLIGHT_COLOR = "yellow"  # relevant source chunks
MARKED_DOCS_ANSWER_MARK_COLOR = ""  # grounded/effective matches (HTML/MD) — empty = plain <mark> (OpenWebUI DOMPurify strips style= attributes)
MARKED_DOCS_ANSWER_ANSI_COLOR = "48;5;214"  # grounded/effective matches (CLI terminal)

# (RESET is defined at line 2)
