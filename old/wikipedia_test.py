from playwright.sync_api import sync_playwright
import re

def get_page(playwright):
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()

    # ---- Actually doing stuff on a page section

    page = context.new_page()
    page.goto("https://en.wikipedia.org/wiki/Gas-turbine_engine")
    # page.get_by_role("link", name="gas turbines").click()

    # page.screenshot(path="wikipedia_test_screenshot.png", full_page=False)

    ## Save page in format good for LLM
    aria_tree = page.locator("body").aria_snapshot(mode="ai")
    aria_tree = trim_aria_fields(aria_tree, 5)

    with open("outputs/test_tree.yaml", "w+", encoding="utf-8") as f:
        f.write(aria_tree)

    # ---- Terminate

    context.close()
    browser.close()

    return aria_tree

def run():
    with sync_playwright() as playwright:
        return get_page(playwright)

def trim_aria_fields(aria_yaml: str, max_content_chars: int) -> str:
    """
    Trim inline text content in ARIA YAML lines matching:
    - role [ref=...]: [inline_text]
    - text: [content]
    
    Preserves structure, annotations, and indentation.
    """
    lines = aria_yaml.split('\n')
    trimmed_lines = []
    
    # Pattern 1: role [ref=...][annotations]: [inline_text]
    # Captures: indent, role, annotations, inline_text
    role_ref_pattern = re.compile(
        r'^(\s*-\s*)'                    # indent + dash
        r'(\w+(?:\s+"[^"]*")?)'          # role (optional quoted name)
        r'(\s+\[ref=[^\]]+\](?:\[[^\]]+\])*)'  # [ref=...] + other annotations
        r':\s*(.*)$'                     # colon + optional inline text
    )
    
    # Pattern 2: text: [content]
    text_pattern = re.compile(r'^(\s*-\s*)text:\s+(.+)$')
    
    for line in lines:
        # Match role [ref]: inline_text
        m = role_ref_pattern.match(line)
        if m:
            indent, role, annotations, inline_text = m.groups()
            if inline_text and len(inline_text) > max_content_chars:
                inline_text = inline_text[:max_content_chars] + "..."
                line = f'{indent}{role}{annotations}: {inline_text}'
            trimmed_lines.append(line)
            continue
        
        # Match text: content
        m = text_pattern.match(line)
        if m:
            indent, content = m.groups()
            if len(content) > max_content_chars:
                content = content[:max_content_chars] + "..."
                line = f'{indent}text: {content}'
            trimmed_lines.append(line)
            continue
        
        trimmed_lines.append(line)
    
    return '\n'.join(trimmed_lines)
