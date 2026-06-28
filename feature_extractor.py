import pyshark
import pandas as pd
import numpy as np
from collections import Counter
from math import log2

# ==========================
# CONFIGURATION
# ==========================

#PCAP_FILE = r"D:\ble\Hour_capture_attacker_staticMAC\Baseline_NoAttacker_1hr.pcapng"
#TSHARK_PATH = r"D:\Wireshark\tshark.exe"

WINDOW_SIZE = 1.0  # seconds

# ==========================
# HELPER FUNCTIONS
# ==========================

def entropy(values):
    if len(values) == 0:
        return 0

    counts = Counter(values)
    total = len(values)

    ent = 0

    for c in counts.values():
        p = c / total
        ent -= p * log2(p)

    return ent

# ==========================
# READ PCAP
# ==========================


def convert_df(PCAP_FILE,TSHARK_PATH):

    cap = pyshark.FileCapture(
    PCAP_FILE,
    tshark_path=TSHARK_PATH,
    keep_packets=False
)

    packets = []

    print("Reading packets...")

    for pkt in cap:

        try:

            row = {}

            # Timestamp
            row["timestamp"] = float(pkt.sniff_timestamp)

            # Frame length
            row["packet_length"] = int(pkt.length)

            # Defaults
            row["mac"] = "unknown"
            row["rssi"] = np.nan
            row["pdu_type"] = "unknown"

            # ----------------------
            # nRF Sniffer layer
            # ----------------------
            for layer in pkt.layers:

                lname = layer.layer_name.lower()

                # RSSI
                try:
                    if hasattr(layer, "rssi"):
                        row["rssi"] = float(layer.rssi)
                except:
                    pass

            # ----------------------
            # BLE layer
            # ----------------------
            if hasattr(pkt, "btle"):

                try:
                    # Advertising address
                    row["mac"] = pkt.btle.advertising_address
                except:
                    pass

                try:
                    # PDU type
                    row["pdu_type"] = pkt.btle.advertising_header_pdu_type
                except:
                    pass

            packets.append(row)

        except:
            continue

    cap.close()

    df = pd.DataFrame(packets)

    print("Packets extracted:", len(df))

    # ==========================
    # WINDOW FEATURES
    # ==========================

    features = []

    start_time = df["timestamp"].min()
    end_time = df["timestamp"].max()

    current = start_time

    while current < end_time:

        window = df[
            (df["timestamp"] >= current) &
            (df["timestamp"] < current + WINDOW_SIZE)
        ]

        if len(window) > 0:

            timestamps = np.sort(
                window["timestamp"].values
            )

            interarrival = np.diff(timestamps)

            features.append({

                # Traffic
                "packet_count":
                    len(window),

                "packets_per_second":
                    len(window) / WINDOW_SIZE,

                # MAC behaviour
                "unique_mac_count":
                    window["mac"].nunique(),

                "mac_entropy":
                    entropy(window["mac"]),

                # Packet lengths
                "avg_packet_length":
                    window["packet_length"].mean(),

                "std_packet_length":
                    window["packet_length"].std(),

                # RSSI
                "avg_rssi":
                    window["rssi"].mean(),

                "std_rssi":
                    window["rssi"].std(),

                # Timing
                "mean_interarrival":
                    np.mean(interarrival)
                    if len(interarrival) > 0 else 0,

                "std_interarrival":
                    np.std(interarrival)
                    if len(interarrival) > 0 else 0,

                # BLE packet types
                "adv_nonconn_count":
                    (
                        window["pdu_type"]
                        .astype(str)
                        .str.contains(
                            "ADV_NONCONN",
                            case=False,
                            na=False
                        )
                    ).sum(),

                "scan_req_count":
                    (
                        window["pdu_type"]
                        .astype(str)
                        .str.contains(
                            "SCAN_REQ",
                            case=False,
                            na=False
                        )
                    ).sum(),

                "label":1

            })

        current += WINDOW_SIZE


    feature_df = pd.DataFrame(features)
    return feature_df

    '''feature_df.to_csv(
        r"D:\ble model\baseline_noattacker.csv",
        index=False
    )

    print(feature_df.head())
    print("Saved to ble_ids_features.csv")'''


