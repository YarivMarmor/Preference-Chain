"""Preference Chain cloud preview; unchanged desktop numerical engine."""
from pathlib import Path
import sys
import csv
import io
import re
import streamlit as st
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from preference_core import preference_distance

EXAMPLE = ("1\n1\n5\n1\n2\n3\n4", "1\n2\n2\n2\n3\n4\n5")
MAX_RANKS = 2000
MAX_BYTES = 100_000

def parse_ranks(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Input exceeds 100,000 characters.")
    vals = [float(v) for v in re.split(r"[,;\s]+", raw.strip()) if v]
    if len(vals) > MAX_RANKS:
        raise ValueError("Cloud preview supports up to 2,000 alternatives.")
    return vals

def csv_result(result):
    f = io.StringIO(newline="")
    writer = csv.writer(f)
    writer.writerow(["metric", "value"])
    writer.writerows(result.items())
    return f.getvalue().encode("utf-8-sig")

def load_example():
    st.session_state.rank1, st.session_state.rank2 = EXAMPLE
    st.session_state.upload_version += 1
    for i in (1, 2):
        st.session_state.pop(f"error{i}", None)

def load_upload(i, key):
    file = st.session_state[key]
    if file is None:
        return
    try:
        if file.size > MAX_BYTES:
            raise ValueError("File exceeds 100 KB.")
        try:
            value = file.getvalue().decode("utf-8-sig")
        except UnicodeDecodeError:
            value = file.getvalue().decode("cp1252")
        st.session_state[f"rank{i}"] = value
        st.session_state.pop(f"error{i}", None)
    except ValueError as exc:
        st.session_state[f"error{i}"] = str(exc)

def main():
    st.set_page_config(page_title="Preference Chain", layout="wide")
    st.title("Preference Chain")
    st.caption("Preference ranking distance · Research preview v0.2.1")
    st.markdown("Vanacore, Marmor & Bashkansky (2019) · [Measurement](https://doi.org/10.1016/j.measurement.2018.11.012)")
    st.write("Compare two rankings of the same alternatives, in the same order. Tied ranks are supported. Enter integers separated by newlines, spaces, commas or semicolons.")
    st.caption("Use non-sensitive inputs only; uploads are processed on the cloud server.")
    for i, value in enumerate(EXAMPLE, 1):
        st.session_state.setdefault(f"rank{i}", value)
    st.session_state.setdefault("upload_version", 0)
    st.button("Load reference example", on_click=load_example)
    columns = st.columns(2)
    for i, col in enumerate(columns, 1):
        with col:
            key = f"file{i}_{st.session_state.upload_version}"
            st.file_uploader(f"Load preference {i} (TXT/CSV)", type=["txt","csv"], key=key, on_change=load_upload, args=(i,key))
            if st.session_state.get(f"error{i}"):
                st.error(st.session_state[f"error{i}"])
            st.text_area(f"Preference {i}", key=f"rank{i}", height=210)
    sig = (st.session_state.rank1, st.session_state.rank2)
    if st.session_state.get("saved") and st.session_state.saved[0] != sig:
        st.session_state.pop("saved")
    if st.button("Calculate", type="primary"):
        try:
            vals = [parse_ranks(x) for x in sig]
            result = preference_distance(*vals)
            st.session_state.saved = (sig, vals, result)
        except (ValueError, OverflowError) as exc:
            st.session_state.pop("saved", None)
            st.error(str(exc))
    if st.session_state.get("saved"):
        _, vals, result = st.session_state.saved
        a,b = st.columns(2)
        a.metric("Cosine similarity", f"{result['cosine']:.9f}")
        b.metric("Normalized angular distance", f"{result['distance']:.9f}")
        st.caption("Distance 0 = identical ordering; distance 1 = reversed ordering. These are descriptive measures, not an inferential test.")
        st.write(f"Numerator: {result['numerator']} · Norm 1: {result['norm1']} · Norm 2: {result['norm2']}")
        st.download_button("Export result (CSV)",csv_result(result),"preference_distance.csv","text/csv")
        st.subheader("Compare ranks")
        import pandas as pd
        df = pd.DataFrame({"Alternative":range(1,len(vals[0])+1),"Preference 1":vals[0],"Preference 2":vals[1]}).set_index("Alternative")
        st.line_chart(df)
        with st.expander("Rankings table"):
            st.dataframe(df)
    with st.expander("Method and scope"):
        st.latex(r"d(P_1,P_2)=\frac{\arccos(\operatorname{Cosine}(P_1,P_2))}{\pi}")
        st.markdown("The original VBA-compatible pairwise ordering engine is unchanged. The v0.2.1 reference example is reproduced, but complete workbook and distance-matrix validation remain pending. Cloud preview limited to 2,000 alternatives and 100 KB uploads. [Original Windows tool and source](https://github.com/YarivMarmor/Preference-Chain).")

if __name__ == "__main__":
    main()
