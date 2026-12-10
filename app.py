import json, os, re, uuid
from pathlib import Path
from typing import Any, Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from database import (
    init_db,
    create_execution,
    update_execution,
    get_all_executions,
    get_execution
)


BASE = Path(__file__).parent
app = FastAPI(title="Motor Insurance Automation Prototype")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
@app.on_event("startup")
def startup():
    init_db()

class ParseRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=5,
        max_length=1000
    )

class PolicyDetails(BaseModel):
    registration_number: str = Field(
        ...,
        min_length=1,
        max_length=20
    )

    business_partner_number: str = Field(
        default="",
        max_length=20
    )

    vehicle_type: Literal["Motor Car", "Motorcycle"]

    coverage: Literal["Comprehensive", "Third Party"]

    place_of_use: Literal["Johor", "Kuala Lumpur"]

    extensions: list[
        Literal[
            "Windscreen",
            "Special Perils",
            "All Drivers",
            "Passenger Liability"
        ]
    ] = Field(default_factory=list)


class IssueRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=5,
        max_length=1000
    )
    details: PolicyDetails

def extract_details(prompt: str) -> dict:
    """Rule-based local parser; no API key required. OpenAI can be added later."""
    p = prompt.lower()
    reg = re.search(
    r'\b(?:[A-Z]{1,3}\d{1,4}|[A-Z]{1,2}\s?\d{1,2}\s?[A-Z]{1,3}\s?\d{1,4})\b',
    prompt,
    re.I
    )
    bp = re.search(r'\b(?:bp|business partner)\s*(?:no|number)?\s*[:#-]?\s*(\d{4,})', prompt, re.I)
    coverage = "Comprehensive" if any(x in p for x in ["comprehensive", "full cover", "full coverage"]) else (
        "Third Party" if "third party" in p else "Comprehensive"
    )
    vehicle = "Motorcycle" if any(x in p for x in ["motorcycle", "motor bike", "bike"]) else "Motor Car"
    extensions = []
    known = ["windscreen", "special perils", "all drivers", "passenger liability", "strike riot and civil commotion"]
    if "all extensions" in p or "all add-ons" in p:
        extensions = ["Windscreen", "Special Perils", "All Drivers", "Passenger Liability"]
    else:
        extensions = [x.title() for x in known if x in p]
    place = "Johor" if "johor" in p else ("Kuala Lumpur" if "kuala lumpur" in p else "")
    return {
        "registration_number": reg.group(0).upper().replace(" ", "") if reg else "",
        "business_partner_number": bp.group(1) if bp else "",
        "coverage": coverage,
        "vehicle_type": vehicle,
        "extensions": extensions,
        "place_of_use": place,
        "raw_prompt": prompt
    }

@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE / "static" / "index.html").read_text(encoding="utf-8")

@app.post("/api/parse")
def parse(req: ParseRequest):
    return extract_details(req.prompt)



@app.post("/api/issue")
async def issue(req: IssueRequest):

    details = req.details.model_dump()
    request_id = str(uuid.uuid4())[:8]

    # Save the original request before starting automation.
    create_execution(
        request_id,
        req.prompt,
        details
    )


    # Mark the execution as running.
    update_execution(
        request_id,
        status="running"
    )

    try:
        result = await run_browser_automation(
            details,
            request_id
        )

        # Save the successful result.
        update_execution(
            request_id,
            status="success",
            policy_number=result.get("policy_number"),
            message=result.get("message")
        )

        return {
            "request_id": request_id,
            **result
        }

    except Exception as exc:

        # Save the failed execution.
        update_execution(
            request_id,
            status="failed",
            error=str(exc),
            message="Automation failed."
        )

        raise HTTPException(
            status_code=500,
            detail=f"Automation failed. Request ID: {request_id}"
        )

@app.get("/api/executions")
def execution_history():
    return get_all_executions()


@app.get("/api/dashboard/summary")
def dashboard_summary():
    executions = get_all_executions()

    total = len(executions)
    successful = sum(
        1 for item in executions if item["status"] == "success"
    )
    failed = sum(
        1 for item in executions if item["status"] == "failed"
    )
    running = sum(
        1 for item in executions if item["status"] == "running"
    )

    return {
        "total": total,
        "successful": successful,
        "failed": failed,
        "running": running
    }

@app.get("/api/executions/{execution_id}")
def execution_detail(execution_id: str):

    execution = get_execution(execution_id)

    if not execution:
        raise HTTPException(
            status_code=404,
            detail="Execution not found"
        )

    return execution

async def run_browser_automation(details: dict, request_id: str):

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=False,
            slow_mo=500
        )

        page = await browser.new_page()

        try:
            await page.goto(
                "http://127.0.0.1:8000/static/mock_portal.html"
            )

            await page.get_by_label(
                "Registration number"
            ).fill(details["registration_number"])

            await page.get_by_label(
                "Business partner number"
            ).fill(
                details.get("business_partner_number") or "10001234"
            )

            await page.get_by_label(
                "Vehicle type"
            ).select_option(details.get("vehicle_type", "Motor Car"))

            await page.get_by_label(
                "Coverage"
            ).select_option(details["coverage"])

            await page.get_by_label(
                "Place of use"
            ).select_option(details.get("place_of_use") or "Johor")

            for extension in details.get("extensions", []):

                checkbox = page.get_by_label(extension, exact=True)

                if await checkbox.count():
                    await checkbox.check()

            await page.get_by_role(
                "button", name="Validate details"
            ).click()

            await page.get_by_text(
                "Details validated", exact=True
            ).wait_for()

            await page.get_by_role(
                "button", name="Issue policy"
            ).click()

            await page.get_by_text(
                "Policy issued successfully", exact=True
            ).wait_for()

            policy_number = await page.locator(
                "#policy-number"
            ).inner_text()

            return {
                "status": "success",
                "message": "Prototype policy issued in the local mock portal.",
                "policy_number": policy_number,
                "request_id": request_id,
                "executed_against": "Included local mock insurance portal"
            }

        finally:
            await browser.close()
