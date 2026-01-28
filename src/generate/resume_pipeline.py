from __future__ import annotations
from typing import Dict, List, Any
from jinja2 import Environment, FileSystemLoader


def render_templates(template_dir: str, context: Dict[str, Any]) -> Dict[str, str]:
    env = Environment(loader=FileSystemLoader(template_dir), autoescape=False)
    resume_t = env.get_template("resume_ats.j2")
    cl_t = env.get_template("cover_letter.j2")
    return {
        "resume": resume_t.render(**context),
        "cover_letter": cl_t.render(**context),
    }
