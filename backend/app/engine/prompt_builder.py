import os
from app.models.analysis import DraftReport

PROMPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prompts")

def _load_prompt_file(filename: str) -> str:
    filepath = os.path.join(PROMPTS_DIR, filename)
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    return ""

def build_prompt(draft: DraftReport) -> str:
    """
    Prompt Builder: Constrói as instruções customizadas para a LLM,
    forçando as restrições estritas do canal lidas de arquivos textuais.
    """
    channel = draft.target_channel.lower()
    
    # Load constraints
    constraints = _load_prompt_file(f"{channel}.txt")
    if not constraints:
        constraints = "Follow the default system instructions."
        
    # Load base template
    base_template = _load_prompt_file("base_template.txt")
    if not base_template:
        # Fallback if file is missing
        base_template = "--- START DRAFT REPORT ({channel}) ---\n{raw_content}\n--- END DRAFT REPORT ---\n\nCONSTRAINTS:\n{constraints}"
        
    prompt = base_template.format(
        channel=channel.upper(),
        raw_content=draft.raw_content,
        constraints=constraints
    )
    
    return prompt.strip()
