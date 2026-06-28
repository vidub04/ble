import streamlit as st
import pandas as pd
from src import predict_capture
import plotly.express as px

pcap_file= r"D:\ble model\original datsets\BLE_Datasets\Hour_capture_attacker_staticMAC\Attacker_100ms_1hr_01.pcapng"


st.set_page_config(
    page_title="BLE IDS Dashboard",
    layout="wide"
)

st.title("Bluetooth Low Energy IDS")

st.write(
    "Random Forest based BLE Attack Detection"
)

if st.button("Start Analysis"):

    with st.spinner("Capturing and analyzing traffic..."):

        result = predict_capture(pcap_file)
        

    total = result["total_windows"]
    attacks = result["attack_windows"]
    benign = result["benign_windows"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Windows",
        total
    )

    col2.metric(
        "Attack Windows",
        attacks
    )

    col3.metric(
        "Benign Windows",
        benign
    )

    if attacks > 0:

        st.error(
            f"⚠ Attack Detected ({attacks} windows)"
        )

    else:

        st.success(
            "✓ No Attack Detected"
        )

    # Probability graph

    probs = result["attack_probs"]

    chart_df = pd.DataFrame({
        "Window": range(1, len(probs)+1),
        "Attack Probability": probs
    })

    fig = px.line(
        chart_df,
        x="Window",
        y="Attack Probability",
        markers=True,
        title="Attack Probability by Window"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

