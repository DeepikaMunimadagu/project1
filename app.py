import streamlit as st
import folium
from streamlit_folium import st_folium
import random
import time
from datetime import datetime
import pandas as pd

# Initialize session state
if "routes" not in st.session_state:
    st.session_state.routes = {}
if "emergency_log" not in st.session_state:
    st.session_state.emergency_log = []
if "user_location" not in st.session_state:
    st.session_state.user_location = [11.0168, 76.9558]
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "route_planner"
if "emergency_services" not in st.session_state:
    st.session_state.emergency_services = None
if "districts_crossed" not in st.session_state:
    st.session_state.districts_crossed = []
if "selected_state" not in st.session_state:
    st.session_state.selected_state = "Tamil Nadu"

# Combined district police numbers for Tamil Nadu and Andhra Pradesh
district_police_numbers = {
    # Tamil Nadu Districts
    "Chennai": ["044-23452320", "044-23452651", "044-25615080"],
    "Coimbatore": ["0422-2300250", "0422-6542222", "0422-2300818"],
    "Madurai": ["0452-2533005", "0452-2350777", "0452-2343387"],
    "Tiruchirappalli": ["0431-2332566", "0431-2706710", "0431-2332828"],
    "Salem": ["0427-2221144", "0427-2211199", "0427-2440477"],
    "Tirunelveli": ["0462-2329045", "0462-2970060", "0462-2970161"],
    "Erode": ["0424-2261200", "0424-2268087", "0424-2998209"],
    "Vellore": ["0416-2232999", "0416-222002"],
    "Thoothukudi": ["0461-2330111", "0461-2340200", "04612340300"],
    "Dindigul": ["0451-2461700", "0451-2461600"],
    "Thanjavur": ["04362-277110", "04373-235761", "04362-277667"],
    "Kanyakumari": ["04652-220047", "04652-220659"],
    "Kanchipuram": ["044-27237720", "044-27233100"],
    "Tiruppur": ["0421-2245000", "0421-2200700", "0421-2200500"],
    "Virudhunagar": ["04562-252300", "04562-252451", "04562-252277"],
    "Karur": ["04324-255500", "04324-267100"],
    "Pudukkottai": ["04322-265613", "04322-266605"],
    "Nagapattinam": ["04365-248777", "04365-243024", "04365-247909"],
    "Namakkal": ["04286280791", "04286280791", "04286280022"],
    "Theni": ["04546-254100"],
    "Ramanathapuram": ["04567-290113", "04567-230740", "04567-230313"],
    "Cuddalore": ["04142-284330", "04142-284353", "04142-284354"],
    "Sivaganga": ["04575-240427", "04575-243244", "04575240587"],
    "Tiruvannamalai": ["04175-233431", "04175-250517", "04175-253480"],
    "Krishnagiri": ["04343-239601", "04343294655"],
    "Dharmapuri": ["04342-230000", "04342-262581", "04342262581"],
    "Nilgiris": ["0423-2223839", "0423-2223840"],
    "Ariyalur": ["04329-222106"],
    "Perambalur": ["04328224970"],
    "Ranipet": ["04172-270209"],
    "Kallakurichi": ["04151-220023"],
    "Tenkasi": ["04633-212455", "04633-299516", "04633-299520"],
    "Chengalpattu": ["044-29540555"],
    # Andhra Pradesh Districts
    "Alluri Sitharama Raju": ["08935-250273", "08935-250380", "08935-250392"],
    "Anakapalli": ["08924-232024", "08924-232037", "08924-232035"],
    "Ananthapuram": ["08554-240105", "08554-274802", "08554-274307"],
    "Annamayya": ["08571-230031", "08571-222033", "08571-222109"],
    "Bapatla": ["08643224310", "08643224036", "08643224036"],
    "Chittoor": ["9440796700", "9440796701", "9490617871"],
    "Dr. B R Ambedkar Konaseema": ["08856235100", "08856233104", "08856231033"],
    "Eluru": ["08812-232662", "08812-230760", "08812-231353"],
    "Guntur": ["0863-2233113", "08645-295487", "08645-2323100"],
    "Kakinada": ["0884-2362000", "0884-2363000", "0884-2362000"],
    "Krishna": ["08672-252800", "08672-223057", "08672-221691"],
    "Kurnool": ["08518-225700", "08518-244039", "08518-220570"],
    "Nandyal": ["08514-294918", "08514-294915", "08514-294917"],
    "Palnadu": ["08647-222999", "08647-230030", "08647-225290"],
    "Parvathipuram Manyam": ["08963-221002", "08944-256233", "08944-250533"],
    "Prakasam": ["08592-286100", "08592-286151", "08592-223533"],
    "Sri Potti Sriramulu Nellore": ["0861-2331933", "0861-2328800", "0861-2300072"],
    "Srikakulam": ["08942-222508", "08942-222566", "08942-222556"],
    "Tirupathi": ["0877-2289044", "0877-2289001", "0877-2289000"],
    "Vizianagaram": ["08922-276163", "08922-276655", "08922-226937"],
    "West Godavari": ["08816-299290", "08816-234333", "08816-223653"],
    "YSR": ["08562-242198", "08562-244993", "08562-224499"],
    "Nandamuri Taraka Ramarao": ["0866-2493333", "0866-2492222", "0866-2490613"],
    "Vishakhapatnam": ["0891-2562709", "0891-2562763", "0891-2525500"],
    "GRP Guntakal": ["08552-226327", "08552-226133", "08552-292633"],
    "GRP Vijayawada": ["0866-2575897", "0866-2574500", "0866-2575897"],
}

# Define ALL districts with boundaries for Tamil Nadu and Andhra Pradesh
districts = {
    # Tamil Nadu Districts (same as before)
    "Chennai": {
        "coords": [13.0827, 80.2707],
        "bounds": [[12.9, 80.1], [13.2, 80.3]],
        "safety_score": 70,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Coimbatore": {
        "coords": [11.0168, 76.9558],
        "bounds": [[10.8, 76.8], [11.2, 77.2]],
        "safety_score": 75,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Madurai": {
        "coords": [9.9252, 78.1198],
        "bounds": [[9.7, 77.9], [10.1, 78.3]],
        "safety_score": 72,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Tiruchirappalli": {
        "coords": [10.7905, 78.7047],
        "bounds": [[10.6, 78.5], [11.0, 78.9]],
        "safety_score": 74,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Salem": {
        "coords": [11.6643, 78.1460],
        "bounds": [[11.4, 77.9], [11.9, 78.4]],
        "safety_score": 73,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Tirunelveli": {
        "coords": [8.7139, 77.7567],
        "bounds": [[8.5, 77.5], [9.0, 78.0]],
        "safety_score": 68,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Erode": {
        "coords": [11.3410, 77.7172],
        "bounds": [[11.1, 77.5], [11.6, 77.9]],
        "safety_score": 71,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Vellore": {
        "coords": [12.9165, 79.1325],
        "bounds": [[12.7, 78.9], [13.2, 79.4]],
        "safety_score": 69,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Thoothukudi": {
        "coords": [8.7642, 78.1348],
        "bounds": [[8.6, 77.9], [9.0, 78.3]],
        "safety_score": 67,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Dindigul": {
        "coords": [10.3621, 77.9695],
        "bounds": [[10.1, 77.7], [10.6, 78.2]],
        "safety_score": 70,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Thanjavur": {
        "coords": [10.7865, 79.1378],
        "bounds": [[10.5, 78.9], [11.1, 79.4]],
        "safety_score": 72,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Kanyakumari": {
        "coords": [8.0883, 77.5385],
        "bounds": [[8.0, 77.3], [8.3, 77.7]],
        "safety_score": 76,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Kanchipuram": {
        "coords": [12.8333, 79.7000],
        "bounds": [[12.6, 79.4], [13.1, 80.0]],
        "safety_score": 71,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Tiruppur": {
        "coords": [11.1085, 77.3411],
        "bounds": [[10.9, 77.1], [11.3, 77.5]],
        "safety_score": 74,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Virudhunagar": {
        "coords": [9.5697, 77.9619],
        "bounds": [[9.3, 77.7], [9.8, 78.2]],
        "safety_score": 69,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Karur": {
        "coords": [10.9603, 78.0767],
        "bounds": [[10.7, 77.8], [11.2, 78.3]],
        "safety_score": 70,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Pudukkottai": {
        "coords": [10.3800, 78.8200],
        "bounds": [[10.1, 78.6], [10.7, 79.0]],
        "safety_score": 68,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Nagapattinam": {
        "coords": [10.7667, 79.8333],
        "bounds": [[10.5, 79.6], [11.0, 80.1]],
        "safety_score": 67,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Namakkal": {
        "coords": [11.2167, 78.1667],
        "bounds": [[11.0, 77.9], [11.5, 78.4]],
        "safety_score": 71,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Theni": {
        "coords": [10.0100, 77.4800],
        "bounds": [[9.8, 77.2], [10.2, 77.7]],
        "safety_score": 70,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Ramanathapuram": {
        "coords": [9.3800, 78.8200],
        "bounds": [[9.1, 78.6], [9.6, 79.0]],
        "safety_score": 66,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Cuddalore": {
        "coords": [11.7500, 79.7500],
        "bounds": [[11.5, 79.5], [12.0, 80.0]],
        "safety_score": 68,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Sivaganga": {
        "coords": [9.8500, 78.4800],
        "bounds": [[9.6, 78.2], [10.1, 78.7]],
        "safety_score": 67,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Tiruvannamalai": {
        "coords": [12.2300, 79.0700],
        "bounds": [[12.0, 78.8], [12.5, 79.3]],
        "safety_score": 69,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Krishnagiri": {
        "coords": [12.5200, 78.2200],
        "bounds": [[12.3, 77.9], [12.8, 78.5]],
        "safety_score": 72,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Dharmapuri": {
        "coords": [12.1200, 78.1600],
        "bounds": [[11.9, 77.9], [12.4, 78.4]],
        "safety_score": 70,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Nilgiris": {
        "coords": [11.4000, 76.7000],
        "bounds": [[11.1, 76.4], [11.7, 77.0]],
        "safety_score": 80,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Ariyalur": {
        "coords": [11.1400, 79.0800],
        "bounds": [[10.9, 78.8], [11.4, 79.3]],
        "safety_score": 69,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Perambalur": {
        "coords": [11.2300, 78.8800],
        "bounds": [[11.0, 78.6], [11.5, 79.1]],
        "safety_score": 68,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Ranipet": {
        "coords": [12.9300, 79.3300],
        "bounds": [[12.7, 79.1], [13.2, 79.5]],
        "safety_score": 71,
        "color": "green",
        "state": "Tamil Nadu",
    },
    "Kallakurichi": {
        "coords": [11.7400, 78.9600],
        "bounds": [[11.5, 78.7], [12.0, 79.2]],
        "safety_score": 69,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Tenkasi": {
        "coords": [8.9600, 77.3100],
        "bounds": [[8.7, 77.0], [9.2, 77.5]],
        "safety_score": 70,
        "color": "orange",
        "state": "Tamil Nadu",
    },
    "Chengalpattu": {
        "coords": [12.6800, 79.9800],
        "bounds": [[12.4, 79.7], [13.0, 80.2]],
        "safety_score": 73,
        "color": "green",
        "state": "Tamil Nadu",
    },
    # Andhra Pradesh Districts
    "Alluri Sitharama Raju": {
        "coords": [17.7819, 82.0358],
        "bounds": [[17.5, 81.8], [18.1, 82.3]],
        "safety_score": 72,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Anakapalli": {
        "coords": [17.6819, 83.0039],
        "bounds": [[17.4, 82.8], [17.9, 83.2]],
        "safety_score": 71,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Ananthapuram": {
        "coords": [14.6819, 77.5988],
        "bounds": [[14.4, 77.3], [15.0, 77.9]],
        "safety_score": 70,
        "color": "orange",
        "state": "Andhra Pradesh",
    },
    "Annamayya": {
        "coords": [13.8519, 78.7519],
        "bounds": [[13.6, 78.5], [14.1, 79.0]],
        "safety_score": 73,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Bapatla": {
        "coords": [15.9049, 80.4673],
        "bounds": [[15.7, 80.2], [16.1, 80.7]],
        "safety_score": 74,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Chittoor": {
        "coords": [13.2189, 79.1009],
        "bounds": [[12.9, 78.8], [13.5, 79.4]],
        "safety_score": 72,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Dr. B R Ambedkar Konaseema": {
        "coords": [16.5519, 82.0319],
        "bounds": [[16.3, 81.8], [16.8, 82.3]],
        "safety_score": 73,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Eluru": {
        "coords": [16.7050, 81.1000],
        "bounds": [[16.5, 80.8], [16.9, 81.3]],
        "safety_score": 71,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Guntur": {
        "coords": [16.3067, 80.4365],
        "bounds": [[16.1, 80.2], [16.5, 80.7]],
        "safety_score": 75,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Kakinada": {
        "coords": [16.9600, 82.2500],
        "bounds": [[16.7, 82.0], [17.2, 82.5]],
        "safety_score": 74,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Krishna": {
        "coords": [16.1833, 80.9000],
        "bounds": [[15.9, 80.6], [16.5, 81.2]],
        "safety_score": 76,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Kurnool": {
        "coords": [15.8333, 78.0500],
        "bounds": [[15.5, 77.8], [16.2, 78.3]],
        "safety_score": 69,
        "color": "orange",
        "state": "Andhra Pradesh",
    },
    "Nandyal": {
        "coords": [15.4800, 78.4800],
        "bounds": [[15.2, 78.2], [15.7, 78.7]],
        "safety_score": 70,
        "color": "orange",
        "state": "Andhra Pradesh",
    },
    "Palnadu": {
        "coords": [16.2500, 80.0500],
        "bounds": [[16.0, 79.8], [16.5, 80.3]],
        "safety_score": 72,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Parvathipuram Manyam": {
        "coords": [18.7819, 83.4258],
        "bounds": [[18.5, 83.2], [19.0, 83.6]],
        "safety_score": 68,
        "color": "orange",
        "state": "Andhra Pradesh",
    },
    "Prakasam": {
        "coords": [15.5000, 79.5000],
        "bounds": [[15.2, 79.2], [15.8, 79.8]],
        "safety_score": 71,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Sri Potti Sriramulu Nellore": {
        "coords": [14.4500, 79.9900],
        "bounds": [[14.2, 79.7], [14.7, 80.2]],
        "safety_score": 73,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Srikakulam": {
        "coords": [18.3000, 83.9000],
        "bounds": [[18.0, 83.6], [18.6, 84.2]],
        "safety_score": 72,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Tirupathi": {
        "coords": [13.6500, 79.4200],
        "bounds": [[13.4, 79.2], [13.9, 79.6]],
        "safety_score": 77,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Vizianagaram": {
        "coords": [18.1167, 83.4167],
        "bounds": [[17.9, 83.2], [18.3, 83.6]],
        "safety_score": 74,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "West Godavari": {
        "coords": [16.9333, 81.6667],
        "bounds": [[16.7, 81.4], [17.2, 81.9]],
        "safety_score": 75,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "YSR": {
        "coords": [14.4819, 78.8239],
        "bounds": [[14.2, 78.6], [14.8, 79.0]],
        "safety_score": 70,
        "color": "orange",
        "state": "Andhra Pradesh",
    },
    "Nandamuri Taraka Ramarao": {
        "coords": [16.2000, 80.3500],
        "bounds": [[15.9, 80.1], [16.5, 80.6]],
        "safety_score": 76,
        "color": "green",
        "state": "Andhra Pradesh",
    },
    "Vishakhapatnam": {
        "coords": [17.6868, 83.2185],
        "bounds": [[17.4, 82.9], [18.0, 83.5]],
        "safety_score": 78,
        "color": "green",
        "state": "Andhra Pradesh",
    },
}

# Major areas within districts (expanded for both states)
# Major areas within districts
areas = {
    # Tamil Nadu Areas (your existing ones)
    "Chennai Central": {
        "coords": [13.0827, 80.2707],
        "district": "Chennai",
        "state": "Tamil Nadu",
        "safety_score": 65,
        "color": "orange",
        "address": "Central Chennai area near Chennai Central Station",
    },
    "Adyar": {
        "coords": [13.0067, 80.2206],
        "district": "Chennai",
        "state": "Tamil Nadu",
        "safety_score": 75,
        "color": "green",
        "address": "Residential area in South Chennai",
    },
    "T. Nagar": {
        "coords": [13.0418, 80.2341],
        "district": "Chennai",
        "state": "Tamil Nadu",
        "safety_score": 70,
        "color": "orange",
        "address": "Commercial shopping district in Chennai",
    },
    "Coimbatore Central": {
        "coords": [11.0168, 76.9558],
        "district": "Coimbatore",
        "state": "Tamil Nadu",
        "safety_score": 75,
        "color": "green",
        "address": "Central business district of Coimbatore",
    },
    "RS Puram": {
        "coords": [11.0100, 76.9600],
        "district": "Coimbatore",
        "state": "Tamil Nadu",
        "safety_score": 78,
        "color": "green",
        "address": "Upscale residential area in Coimbatore",
    },
    "Madurai Central": {
        "coords": [9.9252, 78.1198],
        "district": "Madurai",
        "state": "Tamil Nadu",
        "safety_score": 70,
        "color": "orange",
        "address": "Historic city center near Meenakshi Temple",
    },
    # Andhra Pradesh Areas (ADD THESE NEW ONES)
    "Vishakhapatnam Central": {
        "coords": [17.6868, 83.2185],
        "district": "Vishakhapatnam",
        "state": "Andhra Pradesh",
        "safety_score": 78,
        "color": "green",
        "address": "Port city central area",
    },
    "Vijayawada Central": {
        "coords": [16.5062, 80.6480],
        "district": "Nandamuri Taraka Ramarao",
        "state": "Andhra Pradesh",
        "safety_score": 76,
        "color": "green",
        "address": "Commercial capital",
    },
    "Guntur Central": {
        "coords": [16.3067, 80.4365],
        "district": "Guntur",
        "state": "Andhra Pradesh",
        "safety_score": 75,
        "color": "green",
        "address": "Major city in coastal Andhra",
    },
    "Tirupathi Temple": {
        "coords": [13.6288, 79.4192],
        "district": "Tirupathi",
        "state": "Andhra Pradesh",
        "safety_score": 77,
        "color": "green",
        "address": "Famous temple town",
    },
    "Kakinada Port": {
        "coords": [16.9600, 82.2500],
        "district": "Kakinada",
        "state": "Andhra Pradesh",
        "safety_score": 74,
        "color": "green",
        "address": "Major port city",
    },
    "Rajahmundry Central": {
        "coords": [17.0000, 81.7833],
        "district": "East Godavari",
        "state": "Andhra Pradesh",
        "safety_score": 75,
        "color": "green",
        "address": "Cultural capital",
    },
    "Nellore Central": {
        "coords": [14.4500, 79.9900],
        "district": "Sri Potti Sriramulu Nellore",
        "state": "Andhra Pradesh",
        "safety_score": 73,
        "color": "green",
        "address": "Southern coastal city",
    },
    "Kurnool Central": {
        "coords": [15.8333, 78.0500],
        "district": "Kurnool",
        "state": "Andhra Pradesh",
        "safety_score": 69,
        "color": "orange",
        "address": "Historical city",
    },
    "Anantapur Central": {
        "coords": [14.6819, 77.5988],
        "district": "Ananthapuram",
        "state": "Andhra Pradesh",
        "safety_score": 70,
        "color": "orange",
        "address": "Rayalaseema region",
    },
    "Eluru Central": {
        "coords": [16.7050, 81.1000],
        "district": "Eluru",
        "state": "Andhra Pradesh",
        "safety_score": 71,
        "color": "green",
        "address": "West Godavari district",
    },
    "Kadapa Central": {
        "coords": [14.4742, 78.8242],
        "district": "YSR",
        "state": "Andhra Pradesh",
        "safety_score": 70,
        "color": "orange",
        "address": "Rayalaseema region",
    },
    "Ongole Central": {
        "coords": [15.5000, 79.5000],
        "district": "Prakasam",
        "state": "Andhra Pradesh",
        "safety_score": 71,
        "color": "green",
        "address": "Coastal city",
    },
    "Srikakulam Central": {
        "coords": [18.3000, 83.9000],
        "district": "Srikakulam",
        "state": "Andhra Pradesh",
        "safety_score": 72,
        "color": "green",
        "address": "Northern coastal district",
    },
    "Vizianagaram Central": {
        "coords": [18.1167, 83.4167],
        "district": "Vizianagaram",
        "state": "Andhra Pradesh",
        "safety_score": 74,
        "color": "green",
        "address": "Northern district",
    },
}


# Load emergency services from CSV
def load_emergency_services():
    emergency_services = {}

    try:
        # Load Tamil Nadu services
        tn_df = pd.read_csv("emergency_services_tamilnadu.csv")
        for _, row in tn_df.iterrows():
            emergency_services[row["name"]] = {
                "coords": [row["latitude"], row["longitude"]],
                "type": row["type"],
                "response_time": row["response_time"],
                "contact_number": row["contact_number"],
                "address": row["address"],
                "state": "Tamil Nadu",
            }
        st.sidebar.success(f"✅ Loaded {len(tn_df)} Tamil Nadu emergency services")
    except FileNotFoundError:
        st.sidebar.warning("⚠️ Tamil Nadu CSV file not found")

    try:
        # Load Andhra Pradesh services
        ap_df = pd.read_csv("emergency_services_andhrapradesh.csv")
        for _, row in ap_df.iterrows():
            emergency_services[row["name"]] = {
                "coords": [row["latitude"], row["longitude"]],
                "type": row["type"],
                "response_time": row["response_time"],
                "contact_number": row["contact_number"],
                "address": row["address"],
                "state": "Andhra Pradesh",
            }
        st.sidebar.success(f"✅ Loaded {len(ap_df)} Andhra Pradesh emergency services")
    except FileNotFoundError:
        st.sidebar.warning("⚠️ Andhra Pradesh CSV file not found")

    return emergency_services


class RoutePlanner:
    def __init__(self):
        self.areas = areas
        self.districts = districts

    def calculate_route_safety(self, start, end, waypoints=[]):
        """Calculate safety score for a route and detect ALL districts crossed"""
        points = [start] + waypoints + [end]
        total_safety = 0
        route_coords = []
        districts_crossed = set()

        # Generate detailed route coordinates
        for i in range(len(points) - 1):
            point1 = points[i]
            point2 = points[i + 1]

            segment_safety = self._get_segment_safety(point1, point2)
            total_safety += segment_safety

            # Generate detailed coordinates for this segment
            segment_coords = self._generate_route_coords(point1, point2)
            route_coords.extend(segment_coords)

            # Check EVERY coordinate point in the segment for district crossing
            for coord in segment_coords:
                point_districts = self._detect_district_for_point(coord)
                districts_crossed.update(point_districts)

        avg_safety = total_safety / (len(points) - 1) if len(points) > 1 else 0

        return {
            "safety_score": avg_safety,
            "route_coords": route_coords,
            "waypoints": waypoints,
            "risk_level": self._get_risk_level(avg_safety),
            "districts_crossed": list(districts_crossed),
        }

    def _get_segment_safety(self, point1, point2):
        areas_nearby = []
        for area_name, area_data in self.areas.items():
            dist1 = self._calculate_distance(point1, area_data["coords"])
            dist2 = self._calculate_distance(point2, area_data["coords"])
            if dist1 < 0.02 or dist2 < 0.02:
                areas_nearby.append(area_data["safety_score"])
        return sum(areas_nearby) / len(areas_nearby) if areas_nearby else 50

    def _detect_district_for_point(self, point):
        """Detect which district a single coordinate point falls into"""
        crossed_districts = set()
        for district_name, district_data in self.districts.items():
            bounds = district_data["bounds"]
            # Check if point is within district bounds
            if (
                bounds[0][0] <= point[0] <= bounds[1][0]
                and bounds[0][1] <= point[1] <= bounds[1][1]
            ):
                crossed_districts.add(district_name)
        return crossed_districts

    def _generate_route_coords(self, start, end):
        """Generate detailed coordinates for displaying route on map"""
        coords = []
        steps = 50
        for i in range(steps + 1):
            lat = start[0] + (end[0] - start[0]) * (i / steps)
            lon = start[1] + (end[1] - start[1]) * (i / steps)
            coords.append([lat, lon])
        return coords

    def _calculate_distance(self, coord1, coord2):
        return ((coord1[0] - coord2[0]) ** 2 + (coord1[1] - coord2[1]) ** 2) ** 0.5

    def _get_risk_level(self, safety_score):
        if safety_score >= 80:
            return "Low"
        elif safety_score >= 60:
            return "Medium"
        else:
            return "High"


class EmergencySystem:
    def __init__(self, emergency_services):
        self.services = emergency_services

    def trigger_emergency(self, location, emergency_type="General"):
        timestamp = datetime.now()

        if emergency_type == "Medical Emergency":
            relevant_services = {
                k: v for k, v in self.services.items() if v["type"] == "Hospital"
            }
        elif emergency_type in ["Harassment", "Feeling Unsafe"]:
            relevant_services = {
                k: v
                for k, v in self.services.items()
                if v["type"] in ["Women Help Desk", "Police Station"]
            }
        else:
            relevant_services = self.services

        if not relevant_services:
            relevant_services = self.services

        nearest_service = None
        min_distance = float("inf")

        for service_name, service_data in relevant_services.items():
            distance = self._calculate_distance(location, service_data["coords"])
            if distance < min_distance:
                min_distance = distance
                nearest_service = service_name

        response_time = random.randint(120, 300)

        emergency_data = {
            "timestamp": timestamp,
            "location": location,
            "emergency_type": emergency_type,
            "nearest_service": nearest_service,
            "service_type": (
                self.services[nearest_service]["type"] if nearest_service else "Unknown"
            ),
            "contact_number": (
                self.services[nearest_service]["contact_number"]
                if nearest_service
                else "N/A"
            ),
            "address": (
                self.services[nearest_service]["address"] if nearest_service else "N/A"
            ),
            "estimated_response": f"{response_time//60} min {response_time%60} sec",
            "status": "Help is on the way!",
            "contacts_notified": random.randint(2, 5),
        }

        st.session_state.emergency_log.append(emergency_data)
        return emergency_data

    def _calculate_distance(self, coord1, coord2):
        return ((coord1[0] - coord2[0]) ** 2 + (coord1[1] - coord2[1]) ** 2) ** 0.5


def create_route_map(selected_route=None):
    m = folium.Map(
        location=st.session_state.user_location, zoom_start=7, tiles="OpenStreetMap"
    )

    # Add ALL district boundaries with state-based coloring
    for district_name, district_data in districts.items():
        folium.Rectangle(
            bounds=district_data["bounds"],
            popup=f"""
            <div style="width: 250px;">
                <h4 style="color: {district_data['color']}; margin: 5px 0;">{district_name}</h4>
                <hr style="margin: 5px 0;">
                <p style="margin: 3px 0;"><strong>State:</strong> {district_data['state']}</p>
                <p style="margin: 3px 0;"><strong>Safety Score:</strong> {district_data['safety_score']}/100</p>
                <p style="margin: 3px 0;"><strong>Police Control:</strong> {district_police_numbers[district_name][0]}</p>
            </div>
            """,
            tooltip=f"🗺️ {district_name} ({district_data['state']})",
            color=district_data["color"],
            fillColor=district_data["color"],
            fillOpacity=0.1,
            weight=2,
        ).add_to(m)

    # Add safety zones
    for area_name, area_data in areas.items():
        folium.Circle(
            location=area_data["coords"],
            radius=5000,
            popup=f"""
            <div style="width: 250px;">
                <h4 style="color: {area_data['color']}; margin: 5px 0;">{area_name}</h4>
                <hr style="margin: 5px 0;">
                <p style="margin: 3px 0;"><strong>District:</strong> {area_data['district']}</p>
                <p style="margin: 3px 0;"><strong>State:</strong> {area_data['state']}</p>
                <p style="margin: 3px 0;"><strong>Safety Score:</strong> {area_data['safety_score']}/100</p>
                <p style="margin: 3px 0;"><strong>Area Description:</strong> {area_data['address']}</p>
            </div>
            """,
            tooltip=f"📍 {area_name} - {area_data['district']}",
            color=area_data["color"],
            fillColor=area_data["color"],
            fillOpacity=0.2,
            weight=2,
        ).add_to(m)

    # Add emergency services from CSV
    for service_name, service_data in st.session_state.emergency_services.items():
        try:
            # Validate coordinates
            if (
                isinstance(service_data["coords"], list)
                and len(service_data["coords"]) == 2
                and all(
                    isinstance(coord, (int, float)) for coord in service_data["coords"]
                )
            ):

                icon_color = {
                    "Police Station": "blue",
                    "Hospital": "green",
                    "Women Help Desk": "purple",
                }.get(service_data["type"], "red")

                icon_type = {
                    "Police Station": "shield",
                    "Hospital": "plus",
                    "Women Help Desk": "female",
                }.get(service_data["type"], "info-sign")

                folium.Marker(
                    location=service_data["coords"],
                    popup=f"""
                    <div style="width: 300px;">
                        <h4 style="color: {icon_color}; margin: 5px 0;">{service_name}</h4>
                        <hr style="margin: 5px 0;">
                        <p style="margin: 3px 0;"><strong>Type:</strong> {service_data['type']}</p>
                        <p style="margin: 3px 0;"><strong>Emergency Phone:</strong> {service_data['contact_number']}</p>
                        <p style="margin: 3px 0;"><strong>Response Time:</strong> {service_data['response_time']}</p>
                        <p style="margin: 3px 0;"><strong>Address:</strong> {service_data['address']}</p>
                    </div>
                    """,
                    tooltip=f"🛟 {service_name} - 📞{service_data['contact_number']}",
                    icon=folium.Icon(color=icon_color, icon=icon_type, prefix="fa"),
                ).add_to(m)
        except Exception:
            # Silently skip invalid coordinates
            continue

    # Draw selected route
    if selected_route and "route_coords" in selected_route:
        route_color = {"Low": "green", "Medium": "orange", "High": "red"}.get(
            selected_route["risk_level"], "blue"
        )

        folium.PolyLine(
            selected_route["route_coords"],
            color=route_color,
            weight=6,
            opacity=0.8,
            popup=f"""
            <div style="width: 200px;">
                <h4>Route Information</h4>
                <hr>
                <p><strong>Safety Score:</strong> {selected_route['safety_score']:.1f}/100</p>
                <p><strong>Risk Level:</strong> {selected_route['risk_level']}</p>
                <p><strong>Districts Crossed:</strong> {len(selected_route['districts_crossed'])}</p>
            </div>
            """,
        ).add_to(m)

    return m


def show_district_contacts(district_name):
    if district_name in district_police_numbers:
        st.subheader(f"📞 {district_name} District Police Contacts")
        st.info("**Emergency Control Room Numbers:**")
        for i, number in enumerate(district_police_numbers[district_name], 1):
            st.write(f"{i}. **{number}**")

        st.write("---")
        st.write("**State-wide Emergency Numbers:**")
        if districts[district_name]["state"] == "Tamil Nadu":
            st.write("• **Women Helpline**: 1091")
            st.write("• **Police Control Room**: 100")
            st.write("• **Ambulance**: 102")
            st.write("• **Child Helpline**: 1098")
        else:  # Andhra Pradesh
            st.write("• **Women Helpline**: 181")
            st.write("• **Police Control Room**: 100")
            st.write("• **Ambulance**: 108")
            st.write("• **Child Helpline**: 1098")


def main():
    st.set_page_config(
        page_title="South India Women Safety System", page_icon="👩", layout="wide"
    )

    if st.session_state.emergency_services is None:
        st.session_state.emergency_services = load_emergency_services()

    st.title("👩 South India Women Safety System")
    st.markdown(
        "### Safe Route Planning & Emergency Response across Tamil Nadu and Andhra Pradesh"
    )

    if not st.session_state.emergency_services:
        st.error("Please create the CSV file with emergency services data")
        return

    route_planner = RoutePlanner()
    emergency_system = EmergencySystem(st.session_state.emergency_services)

    st.sidebar.title("🚨 Emergency Services")
    st.sidebar.write("**State Selection:**")
    selected_state = st.sidebar.radio(
        "Choose State", ["Tamil Nadu", "Andhra Pradesh"], key="state_selection"
    )

    st.sidebar.write(f"**{selected_state} Helplines:**")
    if selected_state == "Tamil Nadu":
        st.sidebar.write("📞 Women Helpline: 1091")
        st.sidebar.write("📞 Police: 100")
        st.sidebar.write("📞 Ambulance: 102")
    else:
        st.sidebar.write("📞 Women Helpline: 181")
        st.sidebar.write("📞 Police: 100")
        st.sidebar.write("📞 Ambulance: 108")

    st.sidebar.write("📞 Child Helpline: 1098 (National)")

    st.sidebar.title("Navigation")
    app_mode = st.sidebar.radio(
        "Choose Mode", ["🛣️ Route Planner", "🚨 Emergency Response"], key="app_mode"
    )

    if app_mode == "🛣️ Route Planner":
        render_route_planner(route_planner, selected_state)
    else:
        render_emergency_response(emergency_system, selected_state)


def render_route_planner(route_planner, selected_state):
    st.subheader(f"Plan Your Safe Route Across {selected_state}")

    col1, col2 = st.columns([1, 1.5])

    with col1:
        st.write("### 📍 Route Details")

        # Filter districts by selected state
        state_districts = [
            d for d, data in districts.items() if data["state"] == selected_state
        ]

        start_district = st.selectbox(
            "Start District", state_districts, key="start_district"
        )

        available_start_areas = [
            area
            for area, data in areas.items()
            if data["district"] == start_district and data["state"] == selected_state
        ]

        # Check if there are available areas, if not use district center
        if available_start_areas:
            start_area = st.selectbox(
                "Start Location", available_start_areas, key="start_location"
            )
            start_coords = areas[start_area]["coords"]
        else:
            start_coords = districts[start_district]["coords"]
            start_area = f"{start_district} Center"

        end_district = st.selectbox(
            "Destination District", state_districts, key="end_district"
        )

        available_end_areas = [
            area
            for area, data in areas.items()
            if data["district"] == end_district and data["state"] == selected_state
        ]

        # Check if there are available areas, if not use district center
        if available_end_areas:
            end_area = st.selectbox(
                "Destination", available_end_areas, key="end_location"
            )
            end_coords = areas[end_area]["coords"]
        else:
            end_coords = districts[end_district]["coords"]
            end_area = f"{end_district} Center"

        if st.button("🚦 Find Safe Route", use_container_width=True, key="find_route"):
            route_options = []

            # Direct route
            route1 = route_planner.calculate_route_safety(start_coords, end_coords)
            route1["name"] = "Direct Route"
            route_options.append(route1)

            # Safer route
            safer_waypoints = []
            for area_name, area_data in areas.items():
                if (
                    area_data["safety_score"] >= 75
                    and area_data["state"] == selected_state
                ):
                    safer_waypoints.append(area_data["coords"])
                    if len(safer_waypoints) >= 2:
                        break

            route2 = route_planner.calculate_route_safety(
                start_coords, end_coords, safer_waypoints
            )
            route2["name"] = "Safe Route"
            route_options.append(route2)

            st.session_state.routes = {
                f"route_{i}": route for i, route in enumerate(route_options)
            }
            st.session_state.districts_crossed = route1["districts_crossed"]

    with col2:
        st.write("### 🗺️ Regional Map")

        selected_route = None
        if st.session_state.routes:
            safest_route = max(
                st.session_state.routes.values(), key=lambda x: x["safety_score"]
            )
            selected_route = safest_route

        route_map = create_route_map(selected_route)
        st_folium(route_map, width=700, height=500, key="route_map")

    if st.session_state.routes:
        st.markdown("---")
        st.write("## 📊 Route Analysis")

        # Show route options
        st.write("### 🛣️ Available Routes")
        for route_id, route in st.session_state.routes.items():
            with st.expander(
                f"{route['name']} - Safety Score: {route['safety_score']:.1f}/100"
            ):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Safety Score", f"{route['safety_score']:.1f}/100")
                with col2:
                    st.metric("Risk Level", route["risk_level"])
                with col3:
                    st.metric("Districts Crossed", len(route["districts_crossed"]))

        # Show districts crossed
        if st.session_state.districts_crossed:
            st.write("### 🗺️ Districts Crossed")
            st.write(f"**Total Districts**: {len(st.session_state.districts_crossed)}")

            # Create columns for districts (4 per row)
            district_rows = [
                st.session_state.districts_crossed[i : i + 4]
                for i in range(0, len(st.session_state.districts_crossed), 4)
            ]

            for row in district_rows:
                cols = st.columns(len(row))
                for i, district in enumerate(row):
                    with cols[i]:
                        if st.button(
                            f"📍 {district}",
                            key=f"district_{district}",
                            use_container_width=True,
                        ):
                            st.session_state.selected_district = district

            # Show district contacts if a district is selected
            if "selected_district" in st.session_state:
                show_district_contacts(st.session_state.selected_district)


def render_emergency_response(emergency_system, selected_state):
    st.subheader("🚨 Emergency Response System")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.write("### 🆘 Trigger Emergency Alert")

        emergency_type = st.selectbox(
            "Emergency Type",
            ["Harassment", "Feeling Unsafe", "Medical Emergency", "General Emergency"],
            key="emergency_type",
        )

        # Filter districts by selected state
        state_districts = [
            d for d, data in districts.items() if data["state"] == selected_state
        ]

        current_district = st.selectbox(
            "Your Current District", state_districts, key="emergency_district"
        )

        available_areas = [
            area
            for area, data in areas.items()
            if data["district"] == current_district and data["state"] == selected_state
        ]
        current_area = st.selectbox(
            "Your Location", available_areas, key="emergency_location"
        )

        if st.button("🚨 TRIGGER EMERGENCY", type="primary", use_container_width=True):
            with st.spinner("Alerting emergency services..."):
                location = areas[current_area]["coords"]
                emergency_data = emergency_system.trigger_emergency(
                    location, emergency_type
                )

                # Show emergency alert
                st.error("🚨 EMERGENCY ALERT TRIGGERED!")
                st.write(f"**Emergency Type**: {emergency_data['emergency_type']}")
                st.write(f"**Location**: {current_area}, {current_district}")
                st.write(f"**Nearest Service**: {emergency_data['nearest_service']}")
                st.write(f"**Service Type**: {emergency_data['service_type']}")
                st.write(f"**Contact Number**: {emergency_data['contact_number']}")
                st.write(
                    f"**Estimated Response**: {emergency_data['estimated_response']}"
                )
                st.write(f"**Status**: {emergency_data['status']}")
                st.write(
                    f"**Contacts Notified**: {emergency_data['contacts_notified']} people"
                )

                # Countdown simulation
                progress_bar = st.progress(0)
                status_text = st.empty()
                for i in range(100):
                    progress_bar.progress(i + 1)
                    status_text.text(f"Help arriving in {100 - i} seconds...")
                    time.sleep(0.05)
                status_text.text("✅ Help has arrived!")

    with col2:
        st.write("### 📍 Emergency Services Map")

        # Create emergency map focused on user location
        if "emergency_location" in st.session_state:
            user_location = areas[st.session_state.emergency_location]["coords"]
            emergency_map = folium.Map(location=user_location, zoom_start=12)

            # Add user location
            folium.Marker(
                user_location,
                popup="🚨 YOUR LOCATION",
                tooltip="Your Emergency Location",
                icon=folium.Icon(color="red", icon="user", prefix="fa"),
            ).add_to(emergency_map)

            # Add nearby emergency services
            for (
                service_name,
                service_data,
            ) in st.session_state.emergency_services.items():
                distance = (
                    (user_location[0] - service_data["coords"][0]) ** 2
                    + (user_location[1] - service_data["coords"][1]) ** 2
                ) ** 0.5
                if distance < 0.1:  # Show services within reasonable distance
                    icon_color = (
                        "blue" if service_data["type"] == "Police Station" else "green"
                    )
                    folium.Marker(
                        service_data["coords"],
                        popup=f"{service_name} - {service_data['type']}",
                        tooltip=f"🛟 {service_name}",
                        icon=folium.Icon(color=icon_color),
                    ).add_to(emergency_map)

            st_folium(emergency_map, width=400, height=400)

    # Show emergency history
    if st.session_state.emergency_log:
        st.markdown("---")
        st.write("### 📋 Emergency History")

        for i, emergency in enumerate(reversed(st.session_state.emergency_log[-5:]), 1):
            with st.expander(
                f"Emergency {i} - {emergency['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}"
            ):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Type**: {emergency['emergency_type']}")
                    st.write(f"**Service**: {emergency['nearest_service']}")
                    st.write(f"**Contact**: {emergency['contact_number']}")
                with col2:
                    st.write(f"**Response Time**: {emergency['estimated_response']}")
                    st.write(f"**Status**: {emergency['status']}")
                    st.write(f"**Contacts Notified**: {emergency['contacts_notified']}")


if __name__ == "__main__":
    main()
