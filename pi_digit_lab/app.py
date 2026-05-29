"""Streamlit display mode for Pi Digit Lab."""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from pathlib import Path
from typing import Any

from pi_digit_lab.config import dataclass_config_defaults, field_type_name
from pi_digit_lab.explorer import PiDigitExplorer


def main() -> None:
    import streamlit as st

    explorer = PiDigitExplorer()
    st.set_page_config(page_title="Pi Digit Lab", layout="wide")
    st.title("Pi Digit Lab")

    with st.sidebar:
        data = _data_section(st, explorer)
        preprocessing_steps = _preprocessing_section(st, explorer)
        method_key, method_config = _method_section(st, explorer)
        run = st.button("Run method", type="primary", use_container_width=True)

    if data is None:
        st.info("Choose a source in the sidebar to start.")
        return

    st.caption(f"Loaded `{data.source}` with {data.length:,} digit characters.")
    st.code(data.digits[:250] + ("..." if data.length > 250 else ""), language="text")

    processed = explorer.preprocessing.apply(data, preprocessing_steps)
    if explorer.preprocessing.reports:
        with st.expander("Preprocessing report", expanded=False):
            st.dataframe(
                [
                    {
                        "step": report.step_label,
                        "before": report.before_length,
                        "after": report.after_length,
                    }
                    for report in explorer.preprocessing.reports
                ],
                use_container_width=True,
            )

    st.caption(f"Analysis data length: {processed.length:,} digits.")
    if not run:
        return

    result = explorer.methods.run(method_key, processed, **method_config)
    st.header(result.title)
    if result.summary:
        st.write(result.summary)

    compatible = explorer.visualization.compatible(result)
    if not compatible:
        st.warning("This method did not declare any compatible visualizations.")
        return

    tabs = st.tabs([visualizer_cls.label for visualizer_cls in compatible.values()])
    for tab, visualizer_key in zip(tabs, compatible.keys(), strict=True):
        with tab:
            explorer.visualization.create(visualizer_key).render(result, st)


def _data_section(st: Any, explorer: PiDigitExplorer) -> Any | None:
    st.header("Data")
    loaders = explorer.data.available()
    loader_labels = {key: loader.label for key, loader in loaders.items()}
    loader_key = st.selectbox(
        "Format",
        options=list(loaders),
        format_func=lambda key: loader_labels[key],
    )

    source_type = st.radio("Source", ["Sample path", "Upload", "Paste text"], horizontal=True)
    if source_type == "Sample path":
        default_path = "data/10000.txt" if Path("data/10000.txt").exists() else ""
        path = st.text_input("Path", value=default_path)
        if not path:
            return None
        try:
            return explorer.data.load_path(path, loader_key=loader_key)
        except OSError as exc:
            st.error(str(exc))
            return None

    if source_type == "Upload":
        uploaded = st.file_uploader("Pi digits file")
        if uploaded is None:
            return None
        text = uploaded.getvalue().decode("utf-8", errors="replace")
        return explorer.data.load_text(text, loader_key=loader_key)

    text = st.text_area("Digits", height=160)
    if not text.strip():
        return None
    return explorer.data.load_text(text, loader_key=loader_key)


def _preprocessing_section(st: Any, explorer: PiDigitExplorer) -> list[tuple[str, dict[str, Any]]]:
    st.header("Preprocessing")
    preprocessors = explorer.preprocessing.available()
    labels = {key: preprocessor.label for key, preprocessor in preprocessors.items()}
    selected = st.multiselect(
        "Cascade",
        options=list(preprocessors),
        default=["drop_leading_integer"],
        format_func=lambda key: labels[key],
    )
    configured = []
    for key in selected:
        preprocessor_cls = preprocessors[key]
        with st.expander(preprocessor_cls.label, expanded=False):
            if preprocessor_cls.description:
                st.caption(preprocessor_cls.description)
            configured.append((key, _component_config(st, preprocessor_cls, f"pre_{key}")))
    return configured


def _method_section(st: Any, explorer: PiDigitExplorer) -> tuple[str, dict[str, Any]]:
    st.header("Method")
    methods = explorer.methods.available()
    labels = {key: method.label for key, method in methods.items()}
    method_key = st.selectbox(
        "Approach",
        options=list(methods),
        format_func=lambda key: labels[key],
    )
    method_cls = methods[method_key]
    if method_cls.description:
        st.caption(method_cls.description)
    config = _component_config(st, method_cls, f"method_{method_key}")
    return method_key, config


def _component_config(st: Any, component_cls: type, widget_prefix: str) -> dict[str, Any]:
    defaults = dataclass_config_defaults(component_cls)
    if not defaults or not is_dataclass(component_cls):
        return {}

    config: dict[str, Any] = {}
    for field in fields(component_cls):
        if not field.init or field.name not in defaults:
            continue
        label = field.name.replace("_", " ").title()
        key = f"{widget_prefix}_{field.name}"
        value = defaults[field.name]
        type_name = field_type_name(field.type)
        if type_name == "bool":
            config[field.name] = st.checkbox(label, value=bool(value), key=key)
        elif type_name == "int":
            config[field.name] = int(st.number_input(label, value=int(value), step=1, key=key))
        elif type_name == "float":
            config[field.name] = float(st.number_input(label, value=float(value), key=key))
        else:
            config[field.name] = st.text_input(label, value=str(value), key=key)
    return config


if __name__ == "__main__":
    main()
