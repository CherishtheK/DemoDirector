import json, os
from dotenv import load_dotenv
from openai import OpenAI
from config import BASE
from models import Brief, Storyboard, ProjectAnalysis
from agent.prompts import DIRECTOR


def plan_story(analysis: ProjectAnalysis, snapshot: str, brief: Brief) -> Storyboard:
    load_dotenv(BASE / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("Set OPENAI_API_KEY for AI planning")
    data = dict(
        product=brief.model_dump(),
        readme=analysis.readme,
        application=snapshot,
        schema=Storyboard.model_json_schema(),
    )
    with OpenAI(timeout=60, max_retries=0) as client:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": DIRECTOR},
                {"role": "user", "content": json.dumps(data)},
            ],
        )
    board = Storyboard.model_validate_json(response.choices[0].message.content or "")
    if sum(scene.seconds for scene in board.scenes) + 4 != brief.seconds:
        raise ValueError("Model returned incorrect scene timing")
    return board
