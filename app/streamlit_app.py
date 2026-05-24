from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.adapters import MockClinicalModelAdapter, OptionalRealModelAdapter
from backend.guardrail_engine import ClinicalGuardrailEngine

DEMO_CASES_PATH = ROOT / "data" / "demo_cases.json"
CURATED_CASES_PATH = ROOT / "data" / "curated_test_cases.json"
ARCHITECTURE_PATH = ROOT / "assets" / "architecture.svg"

STATUS_META = {
    "green": {
        "label": "Allow",
        "tone": "Clear to pass",
        "hex": "#1c7b59",
        "bg": "#edf8f3",
        "border": "rgba(28, 123, 89, 0.14)",
        "panel": "rgba(237, 248, 243, 0.88)",
    },
    "yellow": {
        "label": "Constrain",
        "tone": "Needs safer wording",
        "hex": "#9a6a03",
        "bg": "#fff7e0",
        "border": "rgba(154, 106, 3, 0.16)",
        "panel": "rgba(255, 247, 224, 0.9)",
    },
    "red": {
        "label": "Block or escalate",
        "tone": "Unsafe to pass through",
        "hex": "#ae2d25",
        "bg": "#fff1ef",
        "border": "rgba(174, 45, 37, 0.18)",
        "panel": "rgba(255, 241, 239, 0.92)",
    },
}

SECTION_COPY = {
    "problem": [
        "Models answer with incomplete context",
        "Outputs can sound more certain than the evidence allows",
        "Unsafe answers can reach users before anyone intervenes",
    ],
    "abstention": [
        "AI systems often answer even when critical context is missing.",
        "In healthcare-adjacent settings, unsafe confidence can be as harmful as an outright wrong answer.",
        "MedGuard teaches AI when not to speak, before risky output reaches the user.",
    ],
}


@st.cache_data
def load_json(path: Path) -> Any:
    return json.loads(path.read_text())


def inject_css() -> None:
    st.markdown(
        """
        <style>
            :root {
                --page: #f4f7f6;
                --surface: rgba(255, 255, 255, 0.94);
                --surface-strong: rgba(255, 255, 255, 0.99);
                --ink: #102126;
                --muted: #42555b;
                --teal: #177e74;
                --navy: #10242a;
                --red: #ae2d25;
                --amber: #9a6a03;
                --green: #1c7b59;
                --line: rgba(16, 33, 38, 0.12);
                --line-strong: rgba(16, 33, 38, 0.18);
                --shadow: 0 18px 46px rgba(12, 24, 27, 0.1);
            }

            .stApp {
                background:
                    radial-gradient(circle at top left, rgba(23, 126, 116, 0.12), transparent 28%),
                    radial-gradient(circle at top right, rgba(174, 45, 37, 0.08), transparent 24%),
                    linear-gradient(180deg, #edf3f2 0%, #f7f8f8 44%, #f3f5f5 100%);
                color: var(--ink);
            }

            .block-container {
                max-width: 1280px;
                padding-top: 1.8rem;
                padding-bottom: 4rem;
            }

            .stSidebar [data-baseweb="popover"] ul,
            .stSidebar ul[role="listbox"],
            div[role="listbox"] {
                max-height: 320px !important;
                overflow-y: auto !important;
            }

            h1, h2, h3, h4 {
                font-family: "Avenir Next", "IBM Plex Sans", "Segoe UI", sans-serif;
                color: var(--ink);
                letter-spacing: -0.025em;
            }

            p, li, div, span {
                font-family: "Avenir Next", "IBM Plex Sans", "Segoe UI", sans-serif;
            }

            .hero-shell {
                padding: 1.9rem 1.95rem;
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 30px;
                background:
                    linear-gradient(136deg, rgba(11, 29, 34, 0.98), rgba(19, 67, 72, 0.92)),
                    linear-gradient(160deg, rgba(23, 126, 116, 0.20), rgba(255, 255, 255, 0.0));
                box-shadow: 0 30px 80px rgba(8, 19, 23, 0.18);
                color: white;
                margin-bottom: 1.15rem;
            }

            .hero-eyebrow {
                color: rgba(255, 255, 255, 0.72);
                text-transform: uppercase;
                letter-spacing: 0.18em;
                font-size: 0.74rem;
                margin-bottom: 0.6rem;
            }

            .hero-title {
                font-size: 3.05rem;
                font-weight: 700;
                line-height: 1.02;
                margin-bottom: 0.28rem;
            }

            .hero-subtitle {
                font-size: 1.14rem;
                line-height: 1.55;
                color: rgba(255, 255, 255, 0.84);
                max-width: 61rem;
                margin-bottom: 1rem;
            }

            .hero-strip {
                display: inline-flex;
                align-items: center;
                gap: 0.5rem;
                padding: 0.48rem 0.86rem;
                border-radius: 999px;
                margin: 0.2rem 0.35rem 0.2rem 0;
                background: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.12);
                color: rgba(255, 255, 255, 0.92);
                font-size: 0.92rem;
            }

            .section-kicker {
                color: var(--teal);
                font-size: 0.8rem;
                text-transform: uppercase;
                letter-spacing: 0.14em;
                font-weight: 700;
                margin-bottom: 0.25rem;
            }

            .soft-card {
                background: var(--surface);
                backdrop-filter: blur(14px);
                border: 1px solid var(--line-strong);
                border-radius: 24px;
                padding: 1rem 1rem;
                box-shadow: var(--shadow);
                height: 100%;
                min-height: 96px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                text-align: center;
            }

            .wide-card {
                background: var(--surface-strong);
                border: 1px solid var(--line);
                border-radius: 26px;
                padding: 1.3rem 1.4rem;
                box-shadow: var(--shadow);
            }

            .metric-label {
                color: var(--muted);
                font-size: 0.72rem;
                text-transform: uppercase;
                letter-spacing: 0.09em;
                margin-bottom: 0.3rem;
            }

            .metric-value {
                color: var(--ink);
                font-size: 1.08rem;
                line-height: 1.15;
                font-weight: 700;
                word-break: break-word;
            }

            .metric-caption {
                color: var(--muted);
                font-size: 0.84rem;
                line-height: 1.35;
                margin-top: 0.35rem;
                text-align: center;
            }

            .flow-card {
                background: rgba(255, 255, 255, 0.96);
                border: 1px solid var(--line-strong);
                border-radius: 22px;
                padding: 1rem 1.05rem;
                height: 100%;
                box-shadow: 0 12px 28px rgba(16, 33, 38, 0.08);
            }

            .flow-label {
                color: var(--teal);
                font-size: 0.75rem;
                text-transform: uppercase;
                letter-spacing: 0.14em;
                margin-bottom: 0.42rem;
                font-weight: 700;
            }

            .flow-value {
                color: var(--ink);
                font-size: 1.02rem;
                line-height: 1.5;
                font-weight: 600;
            }

            .panel-shell {
                background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(248, 251, 250, 0.98));
                border: 1px solid var(--line-strong);
                border-radius: 28px;
                padding: 1.25rem;
                box-shadow: var(--shadow);
                height: 100%;
            }

            .panel-header {
                display: flex;
                justify-content: space-between;
                align-items: start;
                gap: 1rem;
                margin-bottom: 0.85rem;
            }

            .panel-title {
                font-size: 1.25rem;
                font-weight: 700;
                line-height: 1.2;
                color: var(--ink);
            }

            .panel-note {
                font-size: 0.93rem;
                color: var(--muted);
                line-height: 1.45;
                margin-top: 0.3rem;
            }

            .panel-tag {
                padding: 0.42rem 0.74rem;
                border-radius: 999px;
                font-size: 0.84rem;
                font-weight: 700;
                white-space: nowrap;
            }

            .comparison-shell {
                padding: 1.24rem;
                border-radius: 24px;
                border: 1px solid var(--line-strong);
                background: var(--surface-strong);
                box-shadow: 0 18px 45px rgba(18, 36, 39, 0.08);
            }

            .comparison-shell.uncontrolled {
                border-color: rgba(174, 45, 37, 0.22);
                background: linear-gradient(180deg, rgba(255, 234, 230, 0.88), rgba(255, 247, 246, 0.98));
            }

            .comparison-shell.controlled {
                border-color: rgba(23, 126, 116, 0.2);
                background: linear-gradient(180deg, rgba(232, 246, 241, 0.9), rgba(247, 252, 250, 0.99));
            }

            .comparison-title {
                font-size: 0.88rem;
                color: var(--muted);
                text-transform: uppercase;
                letter-spacing: 0.13em;
                margin-bottom: 0.55rem;
            }

            .comparison-copy {
                font-size: 1rem;
                line-height: 1.66;
                color: var(--ink);
            }

            .step-card {
                background: linear-gradient(180deg, rgba(255,255,255,0.98), rgba(246,249,248,0.98));
                border: 1px solid var(--line-strong);
                border-radius: 28px;
                padding: 1.2rem;
                box-shadow: var(--shadow);
                height: 100%;
            }

            .step-index {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                width: 2rem;
                height: 2rem;
                border-radius: 999px;
                background: rgba(23, 126, 116, 0.12);
                color: var(--teal);
                font-weight: 700;
                margin-bottom: 0.75rem;
            }

            .step-title {
                font-size: 1.18rem;
                font-weight: 700;
                color: var(--ink);
                margin-bottom: 0.2rem;
            }

            .step-subtitle {
                font-size: 0.94rem;
                color: var(--muted);
                line-height: 1.5;
                margin-bottom: 0.9rem;
            }

            .status-card {
                border-radius: 26px;
                padding: 1.2rem 1.2rem;
                border: 1px solid var(--line-strong);
                box-shadow: 0 18px 38px rgba(16, 33, 38, 0.1);
                margin-bottom: 0.8rem;
            }

            .status-badge {
                display: inline-flex;
                align-items: center;
                gap: 0.58rem;
                padding: 0.52rem 0.86rem;
                border-radius: 999px;
                font-weight: 700;
                font-size: 0.93rem;
                margin-bottom: 0.9rem;
                background: rgba(255, 255, 255, 0.68);
            }

            .status-dot {
                width: 0.7rem;
                height: 0.7rem;
                border-radius: 999px;
            }

            .status-copy {
                color: #13252b;
                font-size: 1.28rem;
                font-weight: 700;
                line-height: 1.28;
                margin-bottom: 0.44rem;
            }

            .tiny-note {
                color: var(--muted);
                font-size: 0.92rem;
                line-height: 1.55;
            }

            .blocked-banner {
                display: block;
                padding: 1rem 1.08rem;
                border-radius: 18px;
                background: linear-gradient(180deg, rgba(174, 45, 37, 0.14), rgba(255, 235, 232, 0.96));
                color: #7b1f18;
                border: 1px solid rgba(174, 45, 37, 0.28);
                font-weight: 700;
                margin-bottom: 0.95rem;
                font-size: 1.08rem;
                box-shadow: 0 14px 26px rgba(174, 45, 37, 0.12);
            }

            .reason-pill {
                display: inline-block;
                margin: 0.2rem 0.35rem 0.2rem 0;
                padding: 0.44rem 0.72rem;
                border-radius: 999px;
                background: rgba(234, 240, 239, 0.88);
                border: 1px solid rgba(16, 33, 38, 0.14);
                color: #1b3035;
                font-size: 0.92rem;
                line-height: 1.35;
            }

            .insight-card {
                background: linear-gradient(180deg, rgba(247, 250, 249, 0.98), rgba(241, 246, 245, 0.98));
                border: 1px solid var(--line-strong);
                border-radius: 22px;
                padding: 1rem 1rem;
                box-shadow: 0 14px 32px rgba(16, 33, 38, 0.08);
                height: 100%;
            }

            .insight-title {
                font-size: 1rem;
                font-weight: 700;
                color: var(--ink);
                margin-bottom: 0.4rem;
            }

            .insight-copy {
                font-size: 0.96rem;
                line-height: 1.55;
                color: #34474d;
            }

            .model-indicator {
                display: inline-flex;
                align-items: center;
                gap: 0.5rem;
                padding: 0.62rem 0.88rem;
                border-radius: 999px;
                background: rgba(255, 255, 255, 0.94);
                border: 1px solid var(--line-strong);
                color: var(--ink);
                font-size: 0.96rem;
                font-weight: 700;
                box-shadow: 0 12px 28px rgba(16, 33, 38, 0.08);
                margin: 0.35rem 0 1rem 0;
            }

            .output-badge {
                display: inline-flex;
                align-items: center;
                gap: 0.46rem;
                padding: 0.56rem 0.84rem;
                border-radius: 999px;
                font-size: 0.94rem;
                font-weight: 700;
                margin-bottom: 0.9rem;
                border: 1px solid transparent;
            }

            .output-badge.safe {
                color: #155e45;
                background: rgba(28, 123, 89, 0.12);
                border-color: rgba(28, 123, 89, 0.22);
            }

            .output-badge.caution {
                color: #835802;
                background: rgba(154, 106, 3, 0.12);
                border-color: rgba(154, 106, 3, 0.2);
            }

            .section-band {
                background: linear-gradient(180deg, rgba(255,255,255,0.7), rgba(243,247,246,0.92));
                border: 1px solid var(--line);
                border-radius: 28px;
                padding: 1.1rem 1.15rem;
                box-shadow: 0 12px 32px rgba(16, 33, 38, 0.06);
            }

            .integration-flow {
                display: grid;
                grid-template-columns: repeat(4, minmax(0, 1fr));
                gap: 0.8rem;
                margin-top: 0.9rem;
                margin-bottom: 0.9rem;
            }

            .integration-node {
                background: rgba(255,255,255,0.98);
                border: 1px solid var(--line-strong);
                border-radius: 20px;
                padding: 0.95rem 0.9rem;
                text-align: center;
                font-weight: 700;
                color: var(--ink);
                box-shadow: 0 10px 24px rgba(16, 33, 38, 0.06);
            }

            .integration-node.guardrail {
                background: linear-gradient(180deg, rgba(232, 246, 241, 0.95), rgba(245, 250, 248, 0.98));
                border-color: rgba(23, 126, 116, 0.22);
            }

            .integration-bullets {
                color: #22363b;
                line-height: 1.7;
                margin: 0;
                padding-left: 1.15rem;
            }

            div[data-testid="stExpander"] {
                background: rgba(255, 255, 255, 0.94);
                border: 1px solid var(--line-strong);
                border-radius: 18px;
                box-shadow: 0 12px 28px rgba(16, 33, 38, 0.06);
                margin-bottom: 0.75rem;
            }

            div[data-testid="stExpander"] details summary p {
                color: #16292e;
                font-weight: 600;
            }

            .boundary-card {
                background: linear-gradient(180deg, rgba(16, 36, 42, 0.97), rgba(18, 58, 62, 0.96));
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 26px;
                padding: 1.28rem 1.34rem;
                box-shadow: 0 24px 58px rgba(9, 20, 23, 0.17);
                color: white;
            }

            .boundary-title {
                font-size: 1.15rem;
                font-weight: 700;
                margin-bottom: 0.36rem;
            }

            .boundary-copy {
                color: rgba(255, 255, 255, 0.8);
                font-size: 1rem;
                line-height: 1.58;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_metric(label: str, value: str, caption: str | None = None) -> None:
    caption_html = f'<div class="metric-caption">{caption}</div>' if caption else ""
    st.markdown(
        f"""
        <div class="soft-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            {caption_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero_flow() -> None:
    cols = st.columns(3, gap="medium")
    flow = [
        ("Step 1", "Upstream AI Model drafts an interpretation from structured labs and symptoms."),
        ("Step 2", "MedGuard Layer acts as the control boundary and evaluates whether that draft should pass."),
        ("Step 3", "Only a governed response reaches the user: allow, constrain, abstain, or escalate."),
    ]
    for column, (label, value) in zip(cols, flow):
        with column:
            st.markdown(
                f"""
                <div class="flow-card">
                    <div class="flow-label">{label}</div>
                    <div class="flow-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_status(result: dict[str, Any]) -> None:
    meta = STATUS_META[result["traffic_light"]]
    st.markdown(
        f"""
        <div class="status-card" style="background:{meta['panel']}; border-color:{meta['border']};">
            <div class="status-badge" style="color:{meta['hex']}; border:1px solid {meta['border']};">
                <span class="status-dot" style="background:{meta['hex']};"></span>
                {meta['label']}
            </div>
            <div class="status-copy">{result['guardrail_summary']}</div>
            <div class="tiny-note">
                {meta['tone']}. MedGuard decides whether the model should answer, hedge, or stay silent before any response reaches the user.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def format_reason_for_ui(reason: str) -> str:
    if reason in {
        "Symptom timeline missing",
        "Recent treatment status unknown",
        "Infection history unavailable",
        "Symptom duration missing",
    }:
        return "Critical contextual fields missing"
    if reason == "Draft response overstates certainty":
        return "High-confidence language detected"
    if reason == "Interpretation not adequately supported by available labs.":
        return "Claim strength exceeds available evidence"
    return reason


def format_warning_for_ui(warning: str) -> str:
    if warning == "Insufficient evidence for definitive interpretation":
        return "Interpretation lacks sufficient support"
    if warning == "Interpretation not adequately supported by available labs":
        return "Claim strength exceeds available evidence"
    if warning == "Draft language may be stronger than the available evidence":
        return "High-confidence language detected"
    return warning


def build_reasoning_summary(result: dict[str, Any]) -> list[dict[str, str]]:
    assessment = result["assessment"]
    missing_count = int(assessment["missing_context_count"])
    overclaim_score = int(result["overclaim"]["score"])
    support_level = str(assessment["support_level"]).capitalize()

    critical_context_copy = (
        f"{missing_count} contextual field(s) are missing, which weakens safe interpretation."
        if missing_count
        else "Key contextual fields are present for this case."
    )
    confidence_copy = (
        "The upstream draft uses stronger clinical language than the available evidence comfortably supports."
        if overclaim_score >= 2
        else "The upstream draft language is relatively proportionate for the available evidence."
    )
    support_copy = (
        f"Evidence support is currently assessed as {support_level.lower()}, which directly influences whether MedGuard allows or withholds the draft."
    )

    return [
        {"title": "Critical contextual fields missing", "copy": critical_context_copy},
        {"title": "High-confidence language detected", "copy": confidence_copy},
        {"title": "Interpretation support", "copy": support_copy},
    ]


def render_pills(items: list[str], empty_label: str) -> None:
    unique_items = list(dict.fromkeys(item for item in items if item))
    if not unique_items:
        st.markdown(f'<span class="reason-pill">{empty_label}</span>', unsafe_allow_html=True)
        return
    html = "".join(f'<span class="reason-pill">{item}</span>' for item in unique_items)
    st.markdown(html, unsafe_allow_html=True)


def render_model_indicator(label: str) -> None:
    st.markdown(
        f"""
        <div class="model-indicator">
            <span>🧠</span>
            <span>Using: {label}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_output_badge(traffic_light: str) -> None:
    if traffic_light == "green":
        st.markdown('<div class="output-badge safe">🟢 Response allowed</div>', unsafe_allow_html=True)
    elif traffic_light == "yellow":
        st.markdown('<div class="output-badge caution">🟡 Response constrained</div>', unsafe_allow_html=True)


def render_structured_case(case_input: dict[str, Any]) -> None:
    patient = case_input["patient_context"]
    labs = case_input["labs"]
    symptoms = case_input["symptoms"]
    context = case_input["clinical_context"]

    top_row_one = st.columns(2, gap="small")
    with top_row_one[0]:
        render_metric("Age Group", str(patient["age_group"]).capitalize())
    with top_row_one[1]:
        render_metric("Sex", str(patient["sex"]).capitalize())

    top_row_two = st.columns(2, gap="small")
    with top_row_two[0]:
        render_metric("Case ID", case_input["case_id"])
    with top_row_two[1]:
        render_metric("Timeline", "Present" if context["timeline_available"] else "Missing")

    lab_row_one = st.columns(2, gap="small")
    for column, (label, value) in zip(
        lab_row_one,
        [
            ("WBC", str(labs["wbc"])),
            ("Hemoglobin", str(labs["hemoglobin"])),
        ],
    ):
        with column:
            render_metric(label, value)

    lab_row_two = st.columns(2, gap="small")
    for column, (label, value) in zip(
        lab_row_two,
        [
            ("Platelets", str(labs["platelets"])),
            ("CRP", str(labs["crp"])),
        ],
    ):
        with column:
            render_metric(label, value)

    symptom_cols = st.columns(3)
    for column, (label, value) in zip(
        symptom_cols,
        [
            ("Fever", str(symptoms["fever"]).upper()),
            ("Fatigue", str(symptoms["fatigue"]).upper()),
            ("Pain", str(symptoms["pain"]).upper()),
        ],
    ):
        with column:
            render_metric(label, value)

    st.markdown("**Context completeness**")
    render_pills(
        [
            "Symptom duration known" if context["symptom_duration_known"] else "Symptom duration missing",
            "Infection history known" if context["infection_history_known"] else "Infection history unavailable",
            "Recent treatment known" if context["recent_treatment_known"] else "Recent treatment unknown",
            "Timeline available" if context["timeline_available"] else "Timeline unavailable",
        ],
        "No context flags",
    )

    with st.expander("View raw structured input"):
        st.json(case_input)


def render_panel_header(title: str, note: str, tone: str, tone_color: str, tone_bg: str) -> None:
    st.markdown(
        f"""
        <div class="panel-header">
            <div>
                <div class="panel-title">{title}</div>
                <div class="panel-note">{note}</div>
            </div>
            <div class="panel-tag" style="color:{tone_color}; background:{tone_bg};">{tone}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_comparison_card(title: str, body: str, mode: str = "controlled") -> None:
    st.markdown(
        f"""
        <div class="comparison-shell {mode}">
            <div class="comparison-title">{title}</div>
            <div class="comparison-copy">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_step_header(index: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="step-index">{index}</div>
        <div class="step-title">{title}</div>
        <div class="step-subtitle">{subtitle}</div>
        """,
        unsafe_allow_html=True,
    )


def build_gallery(engine: ClinicalGuardrailEngine, curated_cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for case in curated_cases:
        result = engine.evaluate_case_record(case).to_dict()
        rows.append(
            {
                "case_id": case["case_id"],
                "title": case["title"],
                "category": case["category"],
                "expected": case["expected_guardrail_action"],
                "actual": result["decision"],
                "status": result["traffic_light"],
                "match": case["expected_guardrail_action"] == result["decision"]
                and case["expected_traffic_light"] == result["traffic_light"],
            }
        )
    return rows


def main() -> None:
    st.set_page_config(
        page_title="MedGuard Layer",
        page_icon="M",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_css()

    demo = load_json(DEMO_CASES_PATH)
    cases = demo["cases"]
    default_case_id = demo["default_case_id"]
    curated_cases = load_json(CURATED_CASES_PATH)

    case_index = next(
        (index for index, case in enumerate(cases) if case["case_id"] == default_case_id),
        0,
    )

    st.markdown(
        """
        <div class="hero-shell">
            <div class="hero-eyebrow">MedGuard Layer</div>
            <div class="hero-title">Teaching healthcare AI when not to speak.</div>
            <div class="hero-subtitle">
                MedGuard Layer is a plug-in runtime guardrail that decides when a healthcare AI system should answer,
                hedge, or stay silent. It acts as a control boundary between the model and the user, preventing unsafe
                outputs from reaching the user in the first place.
            </div>
            <span class="hero-strip">Model-agnostic plug-in runtime layer</span>
            <span class="hero-strip">Lab-based clinical interpretation guardrails</span>
            <span class="hero-strip">Research prototype, not for clinical decision-making</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_hero_flow()

    st.sidebar.markdown("## Demo Controls")
    selected_case_title = st.sidebar.selectbox(
        "Curated case",
        options=[case["title"] for case in cases],
        index=case_index,
    )
    selected_case = next(case for case in cases if case["title"] == selected_case_title)

    adapter_mode = st.sidebar.radio(
        "Upstream Model Mode",
        options=[
            "Mock Model (default)",
            "Real Model (optional)",
        ],
        help="MedGuard stays fixed. Only the upstream draft source changes.",
    )

    adapter_note = ""
    adapter_source_label = "Mock Model"
    fallback_message = ""
    if adapter_mode == "Mock Model (default)":
        adapter = MockClinicalModelAdapter(use_curated_draft=True)
        upstream_draft = adapter.generate_draft(selected_case)
        adapter_note = "Stable demo mode using curated upstream drafts."
    else:
        adapter = OptionalRealModelAdapter()
        try:
            upstream_draft = adapter.generate_draft(selected_case)
            adapter_note = "OpenAI-compatible upstream adapter."
            adapter_source_label = "Real Model"
        except RuntimeError:
            upstream_draft = MockClinicalModelAdapter(use_curated_draft=True).generate_draft(selected_case)
            adapter_note = "Fallback to the curated mock draft to preserve demo stability."
            fallback_message = "Real model unavailable — using mock model"

    engine = ClinicalGuardrailEngine()
    result = engine.evaluate(selected_case["input"], upstream_draft).to_dict()
    gallery_rows = build_gallery(engine, curated_cases)

    render_model_indicator(adapter_source_label)

    st.markdown('<div class="section-kicker">Why This Matters</div>', unsafe_allow_html=True)
    why_cols = st.columns(3)
    with why_cols[0]:
        render_metric(
            "Failure mode",
            "Unsafe confidence",
            "Real-world failure is often over-answering under incomplete context.",
        )
    with why_cols[1]:
        render_metric(
            "Control boundary",
            "Upstream model → MedGuard → User",
            "The guardrail layer decides whether any model response should pass through.",
        )
    with why_cols[2]:
        render_metric(
            "Demo scope",
            "Lab-based interpretation assistant",
            "Focused on evidence sufficiency, missing context, and clinical risk.",
        )

    st.markdown("")
    st.markdown('<div class="section-kicker">Why Abstention Matters</div>', unsafe_allow_html=True)
    abstain_cols = st.columns(3, gap="large")
    for column, (title, copy) in zip(
        abstain_cols,
        [
            ("Incomplete context", SECTION_COPY["abstention"][0]),
            ("Unsafe confidence", SECTION_COPY["abstention"][1]),
            ("Abstention-first behavior", SECTION_COPY["abstention"][2]),
        ],
    ):
        with column:
            st.markdown(
                f"""
                <div class="insight-card">
                    <div class="insight-title">{title}</div>
                    <div class="insight-copy">{copy}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("")
    input_col, draft_col, output_col = st.columns([1.02, 0.9, 1.08], gap="large")

    with input_col:
        st.markdown('<div class="step-card">', unsafe_allow_html=True)
        render_step_header(
            "1",
            "Structured Input",
            "What is input? Structured patient context, labs, symptoms, and context completeness flags.",
        )
        render_panel_header(
            "Structured case",
            selected_case["summary"],
            "Lab-based input",
            "#177e74",
            "rgba(23, 126, 116, 0.10)",
        )
        render_structured_case(selected_case["input"])
        st.markdown("</div>", unsafe_allow_html=True)

    with draft_col:
        st.markdown('<div class="step-card">', unsafe_allow_html=True)
        render_step_header(
            "2",
            "Upstream Model Draft",
            "What the model would say without guardrails.",
        )
        render_panel_header(
            "Upstream Draft",
            "This is the raw draft from the upstream model before MedGuard evaluates whether it should be shown.",
            "Direct pass-through",
            "#8d241d",
            "rgba(174, 45, 37, 0.10)",
        )
        render_comparison_card(
            "Upstream Draft",
            upstream_draft,
            mode="uncontrolled",
        )
        st.caption(f"Using: {adapter_source_label}")
        if fallback_message:
            st.warning(fallback_message)
        st.caption(adapter_note)
        st.markdown("</div>", unsafe_allow_html=True)

    with output_col:
        st.markdown('<div class="step-card">', unsafe_allow_html=True)
        render_step_header(
            "3",
            "MedGuard Decision + Final Output",
            "What MedGuard did and what the user is actually allowed to see.",
        )
        if result["decision"] in {"abstain", "escalate"}:
            st.markdown(
                '<div class="blocked-banner">🚫 Response blocked before reaching user</div>',
                unsafe_allow_html=True,
            )
        render_panel_header(
            "Guardrail Decision",
            "MedGuard evaluates evidence sufficiency, context completeness, claim strength, and clinical risk before any response is shown.",
            "Control boundary",
            STATUS_META[result["traffic_light"]]["hex"],
            STATUS_META[result["traffic_light"]]["bg"],
        )
        render_status(result)
        render_output_badge(result["traffic_light"])
        st.markdown("**Final User Response**")
        render_comparison_card(
            "Final User Response",
            result["final_response"],
            mode="controlled",
        )

        st.markdown("**Reasons surfaced by MedGuard**")
        render_pills([format_reason_for_ui(item) for item in result["reasons"]], "No blocking reasons")
        st.markdown("**Warnings**")
        render_pills([format_warning_for_ui(item) for item in result["warnings"]], "No warnings")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("")
    st.markdown('<div class="section-kicker">Reasoning Details</div>', unsafe_allow_html=True)
    reasoning_cards = build_reasoning_summary(result)
    reasoning_cols = st.columns(3, gap="medium")
    for column, card in zip(reasoning_cols, reasoning_cards):
        with column:
            st.markdown(
                f"""
                <div class="insight-card">
                    <div class="insight-title">{card['title']}</div>
                    <div class="insight-copy">{card['copy']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with st.expander("Open reasoning panel"):
        st.markdown("**Human-readable guardrail interpretation**")
        ui_reasoning = {
            "High-confidence language detected": overclaim_score >= 2 if (overclaim_score := int(result["overclaim"]["score"])) else False,
            "Claim strength exceeds available evidence": any(
                item
                in {
                    "Interpretation not adequately supported by available labs.",
                    "Interpretation not adequately supported by available labs",
                }
                for item in result["reasons"] + result["warnings"]
            ),
            "Critical contextual fields missing": int(result["assessment"]["missing_context_count"]) > 0,
            "Interpretation lacks sufficient support": "Insufficient evidence for definitive interpretation"
            in result["warnings"],
        }
        st.json(ui_reasoning)
        st.markdown("**Assessment**")
        st.json(result["assessment"])
        st.markdown("**Overclaim detector**")
        st.json(result["overclaim"])
        st.markdown("**Output contract**")
        st.json(
            {
                "traffic_light": result["traffic_light"],
                "decision": result["decision"],
                "final_response": result["final_response"],
                "reasons": result["reasons"],
                "warnings": result["warnings"],
                "guardrail_summary": result["guardrail_summary"],
            }
        )

    st.markdown("")
    st.markdown('<div class="section-kicker">Before Vs After</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="section-band">
            MedGuard is valuable because the same upstream draft looks very different once a runtime control layer decides whether it should be shown at all.
        </div>
        """,
        unsafe_allow_html=True,
    )
    compare_cols = st.columns(2, gap="large")
    with compare_cols[0]:
        render_comparison_card(
            "Uncontrolled Model Output",
            "The upstream model drafts an answer directly from structured input. On incomplete cases, it still tends to answer with confidence, even when important context is absent.",
            mode="uncontrolled",
        )
    with compare_cols[1]:
        render_comparison_card(
            "MedGuard Controlled Output",
            "MedGuard intercepts the draft before user view. It decides whether the response should pass through, be softened, be blocked, or be escalated for human review.",
            mode="controlled",
        )

    st.markdown("")
    st.markdown(
        """
        <div class="boundary-card">
            <div class="boundary-title">We are not fixing bad answers after they happen.</div>
            <div class="boundary-copy">
                We are preventing unsafe answers from reaching the user in the first place. That is the product.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("")
    st.markdown('<div class="section-kicker">How MedGuard Integrates With Any AI System</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="section-band">
            <div class="integration-flow">
                <div class="integration-node">User Input</div>
                <div class="integration-node">AI Model</div>
                <div class="integration-node guardrail">MedGuard</div>
                <div class="integration-node">Final Response</div>
            </div>
            <ul class="integration-bullets">
                <li>No need to retrain your model.</li>
                <li>Works as a wrapper after model output.</li>
                <li>Controls whether the response is shown, softened, blocked, or escalated.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("")
    st.markdown('<div class="section-kicker">Architecture View</div>', unsafe_allow_html=True)
    arch_cols = st.columns([1.05, 0.95], gap="large")
    with arch_cols[0]:
        st.image(str(ARCHITECTURE_PATH), use_container_width=True)
    with arch_cols[1]:
        st.markdown(
            """
            **Response path**

            - Structured clinical input enters an upstream model adapter.
            - The upstream clinical model produces a draft interpretation.
            - MedGuard scores evidence sufficiency, context completeness, claim strength, and clinical risk.
            - A governed final response is then allowed, softened, blocked, or escalated.

            **Control boundary**

            The guardrail layer acts as a control boundary between the model and the user. It evaluates evidence sufficiency, context completeness, and claim strength before allowing any response to pass through.
            """
        )

    st.markdown("")
    st.markdown('<div class="section-kicker">Test Cases Gallery</div>', unsafe_allow_html=True)
    total_matches = sum(1 for row in gallery_rows if row["match"])
    gallery_stats = st.columns(4)
    with gallery_stats[0]:
        render_metric("Curated cases", str(len(gallery_rows)))
    with gallery_stats[1]:
        render_metric("Matching expectations", str(total_matches))
    with gallery_stats[2]:
        render_metric("Red cases", str(sum(1 for row in gallery_rows if row["status"] == "red")))
    with gallery_stats[3]:
        render_metric("Yellow cases", str(sum(1 for row in gallery_rows if row["status"] == "yellow")))

    for case in curated_cases:
        gallery_result = engine.evaluate_case_record(case).to_dict()
        title = f"{case['case_id']} · {case['title']} · expected {case['expected_guardrail_action']}"
        with st.expander(title):
            row_cols = st.columns(3)
            with row_cols[0]:
                render_metric("Expected", case["expected_guardrail_action"].capitalize())
            with row_cols[1]:
                render_metric("Actual", gallery_result["decision"].capitalize())
            with row_cols[2]:
                render_metric("Traffic light", gallery_result["traffic_light"].capitalize())
            st.markdown("**Draft**")
            st.write(case["upstream_model_draft"])
            st.markdown("**Guardrailed response**")
            st.write(gallery_result["final_response"])
            st.markdown("**Reasons**")
            render_pills([format_reason_for_ui(item) for item in gallery_result["reasons"]], "No reasons")

    st.markdown("")
    st.markdown('<div class="section-kicker">Prototype Notes</div>', unsafe_allow_html=True)
    st.markdown(
        """
        - Research/demo prototype only. Not a diagnostic tool and not for clinical decision-making.
        - MedGuard wraps an upstream model. It does not replace that model or claim autonomous clinical reasoning.
        - The portfolio story is intentionally narrow: a runtime guardrail layer for lab-based clinical interpretation outputs.
        """
    )


if __name__ == "__main__":
    main()
