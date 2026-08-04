import streamlit as st
import pandas as pd
import json
import os
import matplotlib.pyplot as plt

FILE = "players.json"

st.set_page_config(
    page_title="Football Management Dashboard",
    page_icon="",
    layout="wide"
)
st.markdown("""
<style>

/* Main App */
.stApp {
    background-color: #FFFDF5;
    color: #B8860B;
    font-family: "Goudy Old Style", Georgia, serif;
}

/* Headers */
h1, h2, h3 {
    color: #B8860B;
    text-align: center;
    font-family: "Goudy Old Style", Georgia, serif;
}

/* Paragraphs & Labels */
p, label, div, span {
    color: #8B7500 !important;
    font-family: "Goudy Old Style", Georgia, serif;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #FFD700, #DAA520);
}

[data-testid="stSidebar"] * {
    color: white !important;
    font-family: "Goudy Old Style", Georgia, serif;
}

/* Buttons */
.stButton > button {
    background-color: #DAA520;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 18px;
    font-size: 17px;
    font-weight: bold;
    font-family: "Goudy Old Style", Georgia, serif;
}

.stButton > button:hover {
    background-color: #FFD700;
    color: #8B7500;
}

/* Input Boxes */
.stTextInput input,
.stNumberInput input,
textarea {
    background-color: white;
    color: #8B7500;
    border: 2px solid #DAA520;
    border-radius: 8px;
    font-family: "Goudy Old Style", Georgia, serif;
}

/* Select Box */
div[data-baseweb="select"] {
    background-color: white;
    border-radius: 8px;
}

/* Tables */
[data-testid="stDataFrame"] {
    background-color: white;
    border: 2px solid #DAA520;
    border-radius: 8px;
}

/* Metrics */
[data-testid="stMetricValue"] {
    color: #B8860B;
    font-size: 30px;
    font-family: "Goudy Old Style", Georgia, serif;
}

[data-testid="stMetricLabel"] {
    color: #8B7500;
    font-family: "Goudy Old Style", Georgia, serif;
}

/* Success Box */
.stSuccess {
    background-color: #FFF8DC;
    color: #8B7500;
}

/* Info Box */
.stInfo {
    background-color: #FFFBEA;
    color: #8B7500;
}

/* Warning Box */
.stWarning {
    background-color: #FFF3CD;
    color: #8B7500;
}

/* Download Button */
.stDownloadButton > button {
    background-color: #DAA520;
    color: white;
    border-radius: 10px;
    font-family: "Goudy Old Style", Georgia, serif;
}

.stDownloadButton > button:hover {
    background-color: #FFD700;
    color: #8B7500;
}

</style>
""", unsafe_allow_html=True)

def load_data():
    if not os.path.exists(FILE):
        return []

    with open(FILE, "r") as file:
        return json.load(file)

def save_data(data):
    with open(FILE, "w") as file:
        json.dump(data, file, indent=4)

players = load_data()
df = pd.DataFrame(players)

st.title(" Football Management Dashboard")
st.write("Manage football players using Streamlit.")

menu = st.sidebar.selectbox(
    "Choose an Option",
    [
        "Home",
        "View Players",
        "Search Player",
        "Add Player",
        "Statistics"
    ]
)

if menu == "Home":

    st.header("Welcome")

    st.info("This application allows you to manage football player records.")

    if len(df) > 0:
        col1, col2, col3 = st.columns(3)

        col1.metric("Total Players", len(df))
        col2.metric("Total Clubs", df["club"].nunique())
        col3.metric("Total Positions", df["position"].nunique())

elif menu == "View Players":

    st.header("All Players")

    if len(df) == 0:
        st.warning("No players available.")
    else:
        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download CSV",
            csv,
            "players.csv",
            "text/csv"
        )

elif menu == "Search Player":

    st.header("Search Player")

    player_name = st.text_input("Enter Player Name")

    if st.button("Search"):

        result = df[df["name"].str.contains(player_name, case=False, na=False)]

        if len(result) > 0:
            st.success("Player Found")
            st.dataframe(result, use_container_width=True)
        else:
            st.error("Player Not Found")

elif menu == "Add Player":

    st.header("Add New Player")

    player_id = st.number_input("Player ID", min_value=1, step=1)

    name = st.text_input("Player Name")

    position = st.selectbox(
        "Position",
        [
            "Goalkeeper",
            "Defender",
            "Midfielder",
            "Forward",
            "Winger"
        ]
    )

    jersey = st.number_input("Jersey Number", min_value=1, max_value=99)

    club = st.text_input("Club")

    if st.button("Add Player"):

        duplicate = False

        for p in players:
            if p["id"] == player_id:
                duplicate = True
                break

        if duplicate:
            st.error("Player ID already exists.")

        elif name == "" or club == "":
            st.warning("Please fill all fields.")

        else:

            new_player = {
                "id": int(player_id),
                "name": name,
                "position": position,
                "jersey": int(jersey),
                "club": club
            }

            players.append(new_player)

            save_data(players)

            st.success("Player Added Successfully!")

elif menu == "Statistics":

    st.header("Football Statistics")

    if len(df) == 0:
        st.warning("No data available.")

    else:

        st.subheader("Players by Club")

        club_count = df["club"].value_counts()

        st.bar_chart(club_count)

        st.subheader("Players by Position")

        position_count = df["position"].value_counts()

        fig, ax = plt.subplots()

        ax.pie(
            position_count,
            labels=position_count.index,
            autopct="%1.1f%%",
            startangle=90
        )

        ax.axis("equal")

        st.pyplot(fig)

        st.subheader("Club-wise Player Count")

        st.dataframe(club_count.reset_index().rename(
            columns={
                "index": "Club",
                "club": "Players"
            }
        ))