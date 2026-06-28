from feature_extractor import convert_df
import subprocess
import time
import joblib
import pandas as pd

# =========================
# CONFIGURATION
# =========================

TSHARK_PATH = r"D:\Wireshark\tshark.exe"

INTERFACE = "COM8-4.2"

CAPTURE_TIME = 30

MODEL_PATH = r"D:\ble model\models\randomforest_classifier.pkl"

FEATURE_NAMES_PATH = r"D:\ble model\models\feature_names.pkl"

# =========================
# LOAD MODEL
# =========================

model = joblib.load(MODEL_PATH)

feature_names = joblib.load(FEATURE_NAMES_PATH)

# =========================
# CAPTURE FUNCTION
# =========================

def capture_ble():

    timestamp = int(time.time())

    pcap_file = f"capture_{timestamp}.pcapng"

    cmd = [
        TSHARK_PATH,
        "-i",
        INTERFACE,
        "-a",
        f"duration:{CAPTURE_TIME}",
        "-w",
        pcap_file
    ]

    print(f"\nCapturing BLE traffic for {CAPTURE_TIME} seconds...")

    subprocess.run(cmd)

    return pcap_file

# =========================
# PREDICTION FUNCTION
# =========================



def predict_capture(pcap_file):

    #features_df = convert_df(pcap_file,TSHARK_PATH)

    features_df=pd.read_csv(r"D:\ble model\mixed_test.csv")

    #features_df = features_df.fillna(0)

    features_df = features_df[feature_names]

    predictions = model.predict(features_df)

    probabilities = model.predict_proba(features_df)

    #attack_windows = (predictions == 1).sum()

    #total_windows = len(predictions)

    return {
        "total_windows": len(predictions),
        "attack_windows": (predictions == 1).sum(),
        "benign_windows": (predictions == 0).sum(),
        "attack_probs": probabilities[:,1]
    }

    return attack_windows,total_windows  #remove if you want to print"

    '''print("\n========== RESULTS ==========")

    print(f"Total Windows : {total_windows}")
    print(f"Attack Windows: {attack_windows}")

    if attack_windows > 0:

        print("\n⚠ BLE ATTACK DETECTED")

        max_prob = probabilities[:,1].max()

        print(f"Highest Attack Probability: {max_prob:.4f}")

    else:

        print("\n✓ BENIGN TRAFFIC") '''



# =========================
# MAIN
# =========================

#for capturing traffic

'''if __name__ == "__main__":

    while True:

        try:

            pcap_file = capture_ble()

            predict_capture(pcap_file)

        except Exception as e:

            print("Error:", e)

        print("\nWaiting for next capture...\n")'''

##add this section if you want to run this code on custom pcap file in command prompt otherwise it will display on streamlit

pcap_file=r"D:\ble model\original datsets\BLE_Datasets\Hour_capture_attacker_staticMAC\Attacker_100ms_1hr_01.pcapng"

predict_capture(pcap_file)