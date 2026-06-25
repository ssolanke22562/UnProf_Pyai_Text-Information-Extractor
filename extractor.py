#!/usr/bin/env python3
"""
Text Information Extractor

A robust utility for extracting and standardizing emails, phone numbers, and dates
from raw text. Features an educational console showcasing regex findall(), search(),
sub(), and named group capturing, styled beautifully with the 'rich' package.
"""

import re
import json
import argparse
import sys
from pathlib import Path

# Try to import rich components, gracefully handle ImportError
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
    from rich.prompt import Prompt, Confirm
    from rich.columns import Columns
    from rich.syntax import Syntax
    from rich.align import Align
    from rich.theme import Theme
except ImportError:
    print("Error: The 'rich' library is required to run the CLI. Run: pip install rich")
    sys.exit(1)

# Initialize console with custom theme
custom_theme = Theme({
    "info": "dim cyan",
    "warning": "magenta",
    "danger": "bold red",
    "success": "bold green",
    "email": "bold green",
    "phone": "bold cyan",
    "date": "bold yellow",
    "regex": "bold bright_blue",
})
console = Console(theme=custom_theme)

# ==========================================
# REGEX PATTERNS & CONFIG
# ==========================================

# 1. Email Regex
# Matches standard username@domain.tld formats
EMAIL_PATTERN = re.compile(
    r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,}\b'
)

# 2. Phone Number Regex (with capture groups)
# Group 1: Country code (optional, prefix '+', e.g. +1, +91)
# Group 2: Area code (optional parentheses, e.g. 123, (123))
# Group 3: Prefix/Exchange code (3 digits)
# Group 4: Line number (4 digits)
PHONE_PATTERN = re.compile(
    r'(?:\+(\d{1,4})[\s.-]?)?'  # Group 1: country code
    r'\(?(\d{3})\)?'             # Group 2: area code
    r'[\s.-]?'                   # separator
    r'(\d{3})'                   # Group 3: prefix
    r'[\s.-]?'                   # separator
    r'(\d{4})\b'                 # Group 4: line number
)

# Month mappings for text date standardization
MONTHS_MAP = {
    'jan': '01', 'january': '01',
    'feb': '02', 'february': '02',
    'mar': '03', 'march': '03',
    'apr': '04', 'april': '04',
    'may': '05',
    'jun': '06', 'june': '06',
    'jul': '07', 'july': '07',
    'aug': '08', 'august': '08',
    'sep': '09', 'september': '09',
    'oct': '10', 'october': '10',
    'nov': '11', 'november': '11',
    'dec': '12', 'december': '12'
}

# 3. Combined Date Regex using Named Capture Groups and Alternation
# Group "iso": YYYY-MM-DD
# Group "us": MM/DD/YYYY or DD/MM/YYYY
# Group "text1": DD Month YYYY (e.g. 12th Jan 2026)
# Group "text2": Month DD, YYYY (e.g. January 12, 2026)
DATE_PATTERN = re.compile(
    r'(?P<iso>\b(?P<iso_y>\d{4})[-/.](?P<iso_m>\d{1,2})[-/.](?P<iso_d>\d{1,2})\b)'
    r'|(?P<us>\b(?P<us_m>\d{1,2})[-/.](?P<us_d>\d{1,2})[-/.](?P<us_y>\d{4})\b)'
    r'|(?P<text1>\b(?P<t1_d>\d{1,2})(?:st|nd|rd|th)?\s+(?P<t1_m>Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+(?P<t1_y>\d{4})\b)'
    r'|(?P<text2>\b(?P<t2_m>Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+(?P<t2_d>\d{1,2})(?:st|nd|rd|th)?,?\s+(?P<t2_y>\d{4})\b)',
    re.IGNORECASE
)

# Educational Regex explanations for display
REGEX_EXPLANATIONS = {
    "Email Extractor": {
        "pattern": EMAIL_PATTERN.pattern,
        "api_used": "re.findall()",
        "explanation": (
            "[bold cyan]\\b[/bold cyan] : Matches word boundaries to avoid catching parts of longer, invalid strings.\n"
            "[bold cyan][a-zA-Z0-9._%+-]+[/bold cyan] : Matches one or more valid email username characters.\n"
            "[bold cyan]@[/bold cyan] : Matches the literal '@' character.\n"
            "[bold cyan][a-zA-Z0-9.-]+[/bold cyan] : Matches domain name characters (e.g., google, yahoo).\n"
            "[bold cyan]\\.[a-zA-Z]{2,}[/bold cyan] : Matches a dot followed by 2 or more letters for the TLD (e.g., .com, .org, .edu)."
        )
    },
    "Phone Number Extractor (Grouping)": {
        "pattern": PHONE_PATTERN.pattern,
        "api_used": "re.finditer(), re.sub()",
        "explanation": (
            "[bold cyan](?:\\+(\\d{1,4})[\\s.-]?)?[/bold cyan] : Optional country code group. Captures the numeric country prefix to [green]Group 1[/green].\n"
            "[bold cyan]\\(?(\\d{3})\\)?[/bold cyan] : Area code with optional parentheses. Captures area code to [green]Group 2[/green].\n"
            "[bold cyan][\\s.-]?[/bold cyan] : Optional separator (spaces, dots, or hyphens).\n"
            "[bold cyan](\\d{3})[/bold cyan] : Mid exchange-code digits. Captures prefix to [green]Group 3[/green].\n"
            "[bold cyan](\\d{4})\\b[/bold cyan] : Captures last 4 digits to [green]Group 4[/green]."
        )
    },
    "Combined Date Extractor": {
        "pattern": DATE_PATTERN.pattern,
        "api_used": "re.finditer(), re.sub() with Named Groups",
        "explanation": (
            "Uses named capture groups and alternation ([bold cyan]|[/bold cyan]) to match multiple date patterns in a single pass:\n"
            "• [bold yellow]iso[/bold yellow]: [bold]YYYY-MM-DD[/bold] (captures [green]iso_y[/green], [green]iso_m[/green], [green]iso_d[/green]).\n"
            "• [bold yellow]us[/bold yellow]: [bold]MM/DD/YYYY[/bold] or [bold]DD/MM/YYYY[/bold] (captures [green]us_m[/green], [green]us_d[/green], [green]us_y[/green]).\n"
            "• [bold yellow]text1[/bold yellow]: [bold]DD Month YYYY[/bold] (e.g. 15 Jan 2026; captures [green]t1_d[/green], [green]t1_m[/green], [green]t1_y[/green]).\n"
            "• [bold yellow]text2[/bold yellow]: [bold]Month DD, YYYY[/bold] (e.g. June 15, 2026; captures [green]t2_m[/green], [green]t2_d[/green], [green]t2_y[/green])."
        )
    }
}

# ==========================================
# EXTRACTION & STANDARDIZATION LOGIC
# ==========================================

def extract_emails(text: str) -> list:
    """
    Extracts all email addresses from raw text using re.findall().
    """
    # re.findall returns a list of matching substrings
    return EMAIL_PATTERN.findall(text)

def standardize_phone_match(match: re.Match) -> str:
    """
    Given a phone number match, formats it cleanly using groups:
    +CC (AAA) BBB-CCCC or (AAA) BBB-CCCC
    """
    country = match.group(1)
    area = match.group(2)
    prefix = match.group(3)
    line = match.group(4)
    
    if country:
        return f"+{country} ({area}) {prefix}-{line}"
    return f"({area}) {prefix}-{line}"

def extract_phones(text: str) -> list:
    """
    Extracts all phone numbers from raw text using re.finditer() to capture groups,
    and returns a list of dictionaries containing raw and standardized values.
    """
    phones = []
    # re.finditer gives Match objects, letting us check groups
    for match in PHONE_PATTERN.finditer(text):
        phones.append({
            "original": match.group(0),
            "standardized": standardize_phone_match(match),
            "groups": {
                "country_code": match.group(1),
                "area_code": match.group(2),
                "prefix": match.group(3),
                "line_number": match.group(4),
            }
        })
    return phones

def clean_phone_numbers(text: str) -> str:
    """
    Uses re.sub() with a formatting callable to replace all phone numbers
    with their standardized forms.
    """
    # re.sub can take a function as its replacement argument
    return PHONE_PATTERN.sub(standardize_phone_match, text)

def standardize_date_match(match: re.Match) -> str:
    """
    Standardizes dates matched by DATE_PATTERN into ISO format (YYYY-MM-DD).
    """
    groups = match.groupdict()
    
    if groups.get('iso'):
        year = groups['iso_y']
        month = int(groups['iso_m'])
        day = int(groups['iso_d'])
        return f"{year}-{month:02d}-{day:02d}"
        
    elif groups.get('us'):
        year = groups['us_y']
        v1 = int(groups['us_m'])
        v2 = int(groups['us_d'])
        
        # Heuristics to resolve MM/DD vs DD/MM
        if v1 > 12:  # Must be DD/MM/YYYY
            day, month = v1, v2
        elif v2 > 12:  # Must be MM/DD/YYYY
            month, day = v1, v2
        else:
            # Default to US format MM/DD/YYYY
            month, day = v1, v2
        return f"{year}-{month:02d}-{day:02d}"
        
    elif groups.get('text1'):
        year = groups['t1_y']
        month_name = groups['t1_m'].lower()
        month = int(MONTHS_MAP.get(month_name, "01"))
        day = int(groups['t1_d'])
        return f"{year}-{month:02d}-{day:02d}"
        
    elif groups.get('text2'):
        year = groups['t2_y']
        month_name = groups['t2_m'].lower()
        month = int(MONTHS_MAP.get(month_name, "01"))
        day = int(groups['t2_d'])
        return f"{year}-{month:02d}-{day:02d}"
        
    return match.group(0)

def extract_dates(text: str) -> list:
    """
    Extracts dates from raw text using the combined DATE_PATTERN.
    """
    dates = []
    for match in DATE_PATTERN.finditer(text):
        # Identify matched category
        groups = match.groupdict()
        category = "Unknown"
        if groups.get('iso'):
            category = "ISO (YYYY-MM-DD)"
        elif groups.get('us'):
            v1 = int(groups['us_m'])
            v2 = int(groups['us_d'])
            if v1 > 12:
                category = "Numeric (DD-MM-YYYY)"
            else:
                category = "Numeric (MM/DD/YYYY)"
        elif groups.get('text1'):
            category = "Text (DD Month YYYY)"
        elif groups.get('text2'):
            category = "Text (Month DD, YYYY)"
            
        dates.append({
            "original": match.group(0),
            "standardized": standardize_date_match(match),
            "format": category
        })
    return dates

def clean_dates(text: str) -> str:
    """
    Uses re.sub() with standardization logic to format all dates to YYYY-MM-DD.
    """
    return DATE_PATTERN.sub(standardize_date_match, text)

def clean_all_text(text: str) -> str:
    """
    Performs full text cleanup by standardizing emails (lowercase),
    phone numbers (standardized), and dates (ISO standardized).
    """
    cleaned = text
    cleaned = EMAIL_PATTERN.sub(lambda m: m.group(0).lower(), cleaned)
    cleaned = clean_phone_numbers(cleaned)
    cleaned = clean_dates(cleaned)
    return cleaned

# ==========================================
# VISUAL HIGHLIGHTING & STYLING FOR CLI
# ==========================================

def get_highlighted_text(text: str) -> Text:
    """
    Generates a rich Text object with colors highlighting extracted entities.
    - Emails: Green
    - Phones: Cyan
    - Dates: Yellow/Magenta
    """
    rich_text = Text(text)
    
    # 1. Emails
    for match in EMAIL_PATTERN.finditer(text):
        start, end = match.span()
        rich_text.stylize("email", start, end)
        
    # 2. Phones
    for match in PHONE_PATTERN.finditer(text):
        start, end = match.span()
        rich_text.stylize("phone", start, end)
        
    # 3. Dates
    for match in DATE_PATTERN.finditer(text):
        start, end = match.span()
        rich_text.stylize("date", start, end)
        
    return rich_text

# ==========================================
# CLI INTERACTION & DISPLAY CONTROLLERS
# ==========================================

def show_regex_explanations():
    """
    Renders standard documentation explaining the Regexes used,
    their patterns, and matched subgroups.
    """
    console.print("\n[bold regex]=== Regex Reference & Explanations ===[/bold regex]\n")
    for title, details in REGEX_EXPLANATIONS.items():
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_row("[bold white]Pattern Name:[/bold white]", f"[bold yellow]{title}[/bold yellow]")
        table.add_row("[bold white]API / Method:[/bold white]", f"[italic green]{details['api_used']}[/italic green]")
        
        # Display the regex code block
        code_syntax = Syntax(details['pattern'], "regex", theme="monokai", word_wrap=True)
        table.add_row("[bold white]Regex Pattern:[/bold white]", code_syntax)
        
        table.add_row("[bold white]How It Works:[/bold white]", details['explanation'])
        
        panel = Panel(table, border_style="bright_blue", expand=True)
        console.print(panel)
        console.print()

def display_extraction_results(text: str):
    """
    Extracts all info, standardizes it, and outputs beautiful summary tables.
    """
    emails = extract_emails(text)
    phones = extract_phones(text)
    dates = extract_dates(text)
    
    console.print("\n[bold cyan]⚡ Processing Finished! Here is your extracted info:[/bold cyan]\n")
    
    # 1. Email table
    if emails:
        email_table = Table(title="📧 Extracted Emails", border_style="success", expand=True)
        email_table.add_column("No.", style="dim", width=4)
        email_table.add_column("Raw Extracted Email", style="email")
        email_table.add_column("Standardized Email", style="bold green")
        for i, email in enumerate(emails, 1):
            email_table.add_row(str(i), email, email.lower())
        console.print(email_table)
    else:
        console.print("[warning]No emails found in the input text.[/warning]")
        
    console.print()

    # 2. Phone table
    if phones:
        phone_table = Table(title="📱 Extracted Phone Numbers", border_style="phone", expand=True)
        phone_table.add_column("No.", style="dim", width=4)
        phone_table.add_column("Raw Extracted Phone", style="phone")
        phone_table.add_column("Standardized", style="bold cyan")
        phone_table.add_column("Captured Groups (CC / Area / Pref / Line)", style="dim")
        for i, phone in enumerate(phones, 1):
            cc = phone["groups"]["country_code"] or "N/A"
            area = phone["groups"]["area_code"]
            pref = phone["groups"]["prefix"]
            line = phone["groups"]["line_number"]
            group_desc = f"+{cc} | ({area}) | {pref} | {line}"
            phone_table.add_row(str(i), phone["original"], phone["standardized"], group_desc)
        console.print(phone_table)
    else:
        console.print("[warning]No phone numbers found in the input text.[/warning]")
        
    console.print()

    # 3. Date table
    if dates:
        date_table = Table(title="📅 Extracted Dates", border_style="date", expand=True)
        date_table.add_column("No.", style="dim", width=4)
        date_table.add_column("Raw Extracted Date", style="date")
        date_table.add_column("ISO Format (YYYY-MM-DD)", style="bold yellow")
        date_table.add_column("Original Format Detected", style="italic dim")
        for i, dt in enumerate(dates, 1):
            date_table.add_row(str(i), dt["original"], dt["standardized"], dt["format"])
        console.print(date_table)
    else:
        console.print("[warning]No dates found in the input text.[/warning]")
        
    console.print()

    # 4. Comparative Visual Panel
    console.print(Panel(
        get_highlighted_text(text),
        title="🔍 Highlighted Input (Green: Email, Cyan: Phone, Yellow: Date)",
        border_style="dim white",
        padding=(1, 2)
    ))
    
    console.print()
    
    # 5. Cleaned text display
    cleaned_text = clean_all_text(text)
    if cleaned_text != text:
        console.print(Panel(
            cleaned_text,
            title="✨ Cleaned & Standardized Text Output (Using re.sub)",
            border_style="success",
            padding=(1, 2)
        ))
    else:
        console.print("[info]No cleaning required. Text is already standardized.[/info]")

def run_interactive_mode():
    """
    Main loop for interactive menu-driven console.
    """
    welcome_msg = Align.center(
        Panel(
            "[bold white]Text Information Extractor[/bold white]\n"
            "[dim]A sleek, regex-powered text parsing & learning tool[/dim]\n\n"
            "Features standard-compliant extraction for [success]Emails[/success], "
            "[phone]Phone Numbers[/phone], and [date]Dates[/date].",
            border_style="bright_blue",
            expand=False,
            padding=(1, 4)
        )
    )
    
    while True:
        console.clear()
        console.print(welcome_msg)
        console.print()
        
        console.print("[bold yellow]Menu Options:[/bold yellow]")
        console.print("  [bold cyan]1.[/bold cyan] Extract from pasted/typed text")
        console.print("  [bold cyan]2.[/bold cyan] Extract from a file")
        console.print("  [bold cyan]3.[/bold cyan] View Regex pattern documentation")
        console.print("  [bold cyan]4.[/bold cyan] Exit")
        console.print()
        
        choice = Prompt.ask("Choose an option", choices=["1", "2", "3", "4"], default="1")
        
        if choice == "1":
            console.print("\n[info]Enter/paste your raw text (type 'END' on a new line when done):[/info]")
            lines = []
            while True:
                try:
                    line = input()
                    if line.strip() == "END":
                        break
                    lines.append(line)
                except KeyboardInterrupt:
                    break
            
            raw_text = "\n".join(lines)
            if not raw_text.strip():
                console.print("[danger]Error: Input text was empty.[/danger]")
                Prompt.ask("Press Enter to continue...")
                continue
                
            display_extraction_results(raw_text)
            Prompt.ask("\nPress Enter to return to main menu...")
            
        elif choice == "2":
            file_path_str = Prompt.ask("\nEnter absolute or relative path to the text file")
            path = Path(file_path_str)
            if not path.is_file():
                console.print(f"[danger]Error: File '{file_path_str}' does not exist or is not a file.[/danger]")
                Prompt.ask("Press Enter to continue...")
                continue
            
            try:
                content = path.read_text(encoding="utf-8")
                display_extraction_results(content)
            except Exception as e:
                console.print(f"[danger]Error reading file: {e}[/danger]")
                
            Prompt.ask("\nPress Enter to return to main menu...")
            
        elif choice == "3":
            show_regex_explanations()
            Prompt.ask("Press Enter to return to main menu...")
            
        elif choice == "4":
            console.print("\n[bold success]Goodbye![/bold success] 👋")
            break

# ==========================================
# MAIN EXECUTION ENTRYPOINT
# ==========================================

def main():
    parser = argparse.ArgumentParser(
        description="Text Information Extractor - Interactive regex parser and text cleanser."
    )
    parser.add_argument(
        "file", 
        nargs="?", 
        help="Optional path to a text file. If provided, processes file and outputs structure directly."
    )
    parser.add_argument(
        "-o", "--output", 
        help="Optional path to export extracted data in JSON format."
    )
    parser.add_argument(
        "-e", "--explain", 
        action="store_true", 
        help="Display reference explanations for all regex patterns used."
    )
    parser.add_argument(
        "-c", "--clean", 
        action="store_true", 
        help="Print the standardized/cleaned version of the text file directly to standard out."
    )
    
    args = parser.parse_args()
    
    # If explanations requested
    if args.explain:
        show_regex_explanations()
        sys.exit(0)
        
    # If a file was passed as argument
    if args.file:
        path = Path(args.file)
        if not path.is_file():
            console.print(f"[danger]Error: File '{args.file}' does not exist.[/danger]", file=sys.stderr)
            sys.exit(1)
            
        try:
            content = path.read_text(encoding="utf-8")
        except Exception as e:
            console.print(f"[danger]Error reading file: {e}[/danger]", file=sys.stderr)
            sys.exit(1)
            
        if args.clean:
            # Just print the cleaned text
            sys.stdout.write(clean_all_text(content))
            sys.exit(0)
            
        # Parse and show extraction summary
        display_extraction_results(content)
        
        # If output file specified, write JSON data
        if args.output:
            out_data = {
                "emails": extract_emails(content),
                "phones": extract_phones(content),
                "dates": extract_dates(content)
            }
            try:
                Path(args.output).write_text(json.dumps(out_data, indent=4), encoding="utf-8")
                console.print(f"[success]Successfully exported extraction details to '{args.output}'[/success]")
            except Exception as e:
                console.print(f"[danger]Failed to save JSON output: {e}[/danger]", file=sys.stderr)
                sys.exit(1)
                
    else:
        # Launch Interactive Menu Loop
        try:
            run_interactive_mode()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[bold success]Goodbye![/bold success] 👋")
            sys.exit(0)

if __name__ == "__main__":
    main()
