from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / "src" / "uxotcc.uxb").read_text(encoding="utf-8")
upper = source.upper()
# Remove uXBasic apostrophe comments before checking forbidden syntax.
code_upper = "\n".join(line.split("'", 1)[0] for line in upper.splitlines())

banned = [
    r"\bPARALLEL\b", r"\bTASK\b", r"\bRAISEEVENT\b", r"\bRAISE\s+EVENT\b",
    r"\bSTART\s+TASK\b", r"\bTASK_IS_RUNNING\b", r"\bSTR\$\b", r"\bHEX\$\b",
    r"\bPEEKQ\b", r"\bPOKEQ\b", r"\bPEEKS\b", r"\bCBYTE\b", r"^\s*REM\b",
]
for pattern in banned:
    assert not re.search(pattern, code_upper, re.MULTILINE), pattern

required = [
    "PIPE NORMALIZESOURCE", "PIPE COMPILEDUAL", "EVENT COMPILEREVENT",
    "PARALEL VALIDATEX64", "PARALEL VALIDATEWAT", "SLOT", "TRIGGER",
    "OPEN ASM_OUT FOR OUTPUT", "OPEN WAT_OUT FOR OUTPUT",
    "OP_WHILE_BEGIN", "OP_CALL", "I32.DIV_S", "BITS 64",
]
for text in required:
    assert text in upper, text

pairs = {
    "PIPE": (len(re.findall(r"^PIPE\b", code_upper, re.MULTILINE)), len(re.findall(r"^END PIPE\b", code_upper, re.MULTILINE))),
    "EVENT": (len(re.findall(r"^EVENT\b", code_upper, re.MULTILINE)), len(re.findall(r"^END EVENT\b", code_upper, re.MULTILINE))),
    "PARALEL": (len(re.findall(r"^PARALEL\b", code_upper, re.MULTILINE)), len(re.findall(r"^END PARALEL\b", code_upper, re.MULTILINE))),
    "SUB": (len(re.findall(r"^SUB\b", code_upper, re.MULTILINE)), len(re.findall(r"^END SUB\b", code_upper, re.MULTILINE))),
    "FUNCTION": (len(re.findall(r"^FUNCTION\b", code_upper, re.MULTILINE)), len(re.findall(r"^END FUNCTION\b", code_upper, re.MULTILINE))),
    "MAIN": (len(re.findall(r"^MAIN\b", code_upper, re.MULTILINE)), len(re.findall(r"^END MAIN\b", code_upper, re.MULTILINE))),
}
for name, (opens, closes) in pairs.items():
    assert opens == closes, (name, opens, closes)

print("STATIC_CONTRACT_PASS")
print(f"lines={source.count(chr(10))+1}")
print(pairs)
