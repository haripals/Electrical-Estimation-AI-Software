import streamlit as st
import pandas as pd
import math
import ezdxf

st.set_page_config(page_title="Electrical Estimation AI", layout="wide")

st.title("⚡ Electrical Estimation AI Software")

# -----------------------------
# Session storage for dashboard
# -----------------------------

if "history" not in st.session_state:
    st.session_state.history = []

# -----------------------------------
# Cable Database
# -----------------------------------

cable_db = pd.DataFrame({

    "size":[
        "4C x 6 sqmm",
        "4C x 10 sqmm",
        "4C x 16 sqmm",
        "4C x 25 sqmm",
        "4C x 35 sqmm"
    ],

    "current":[
        32,
        45,
        70,
        95,
        125
    ]

})

# -----------------------------------
# Cable Functions
# -----------------------------------

def motor_current(power_kw, voltage=415, pf=0.85):

    current = power_kw*1000/(math.sqrt(3)*voltage*pf)

    return round(current,2)


def select_cable(current):

    for i,row in cable_db.iterrows():

        if current <= row["current"]:
            return row["size"]

    return "Consult Engineer"

# -----------------------------------
# Transformer Sizing
# -----------------------------------

def transformer_size(load_kw, pf=0.9):

    kva = load_kw/pf

    return round(kva*1.25)

# -----------------------------------
# Motor Feeder BOM
# -----------------------------------

def motor_feeder_bom(type):

    if type=="DOL":
        return {"MCCB":1,"Contactor":1,"Overload Relay":1}

    elif type=="Star Delta":
        return {"MCCB":1,"Contactor":3,"Timer":1,"Overload Relay":1}

    elif type=="VFD":
        return {"MCCB":1,"VFD":1}

# -----------------------------------
# Tender Price
# -----------------------------------

def tender_price(material, labour, overhead=10, profit=10):

    overhead_cost = material*overhead/100
    profit_cost = (material+overhead_cost)*profit/100

    total = material+labour+overhead_cost+profit_cost

    return total

# -----------------------------------
# AutoCAD DXF
# -----------------------------------

def extract_blocks(file):

    doc = ezdxf.readfile(file)
    msp = doc.modelspace()

    blocks={}

    for entity in msp:

        if entity.dxftype()=="INSERT":

            name = entity.dxf.name

            if name not in blocks:
                blocks[name]=1
            else:
                blocks[name]+=1

    return blocks

# -----------------------------------
# Sidebar Menu
# -----------------------------------

menu = st.sidebar.selectbox(

    "Select Tool",

    [
        "Dashboard",
        "Cable Sizing",
        "Transformer Sizing",
        "Motor Feeder",
        "AutoCAD BOQ",
        "Tender Pricing"
    ]

)

# -----------------------------------
# DASHBOARD
# -----------------------------------

if menu=="Dashboard":

    st.header("📊 Engineering Dashboard")

    col1,col2,col3 = st.columns(3)

    col1.metric("Feeder Calculations", len(st.session_state.history))
    col2.metric("Cable Sizes Available", len(cable_db))
    col3.metric("System Voltage","415V")

    st.subheader("Recent Feeder Calculations")

    if st.session_state.history:

        df = pd.DataFrame(st.session_state.history)

        st.dataframe(df,use_container_width=True)

    else:

        st.info("No feeder calculations yet")

# -----------------------------------
# Cable Sizing
# -----------------------------------

elif menu=="Cable Sizing":

    st.header("Cable Sizing Calculator")

    power = st.number_input("Motor Power (kW)",0.0)

    if st.button("Calculate"):

        current = motor_current(power)
        cable = select_cable(current)

        st.success(f"Motor Current: {current} A")
        st.success(f"Recommended Cable: {cable}")

# -----------------------------------
# Transformer
# -----------------------------------

elif menu=="Transformer Sizing":

    st.header("Transformer Sizing")

    load = st.number_input("Total Load (kW)",0.0)

    if st.button("Calculate Transformer"):

        kva = transformer_size(load)

        st.success(f"Recommended Transformer: {kva} kVA")

# -----------------------------------
# Motor Feeder
# -----------------------------------

elif menu=="Motor Feeder":

    st.header("Motor Feeder Calculator")

    col1,col2 = st.columns(2)

    power = col1.number_input("Motor Power (kW)",0.0)
    voltage = col2.number_input("Voltage",415)

    if st.button("Calculate Feeder"):

        current = motor_current(power,voltage)

        if power<7.5:
            starter="DOL"
        elif power<30:
            starter="Star Delta"
        else:
            starter="VFD"

        bom = motor_feeder_bom(starter)

        st.success(f"Motor Current: {current} A")
        st.success(f"Starter Type: {starter}")

        st.write("Feeder BOM")
        st.json(bom)

        st.session_state.history.append({

            "Motor kW":power,
            "Voltage":voltage,
            "Current":current,
            "Starter":starter

        })

# -----------------------------------
# AutoCAD BOQ
# -----------------------------------

elif menu=="AutoCAD BOQ":

    st.header("AutoCAD BOQ Extraction")

    uploaded = st.file_uploader("Upload DXF")

    if uploaded:

        result = extract_blocks(uploaded)

        st.write("Detected Blocks")

        st.json(result)

# -----------------------------------
# Tender Pricing
# -----------------------------------

elif menu=="Tender Pricing":

    st.header("Tender Price Calculator")

    material = st.number_input("Material Cost")
    labour = st.number_input("Labour Cost")

    if st.button("Calculate Price"):

        price = tender_price(material,labour)

        st.success(f"Final Tender Price: {price}")
