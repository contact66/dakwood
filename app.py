import streamlit as st
import os
import base64
from PIL import Image
from io import BytesIO
from st_clickable_images import clickable_images

# --- 1. CONFIGURATION ---
# 'auto' means: Open on PC, Closed on Phone (Perfect for what you want)
st.set_page_config(page_title="Dakwood ", layout="wide", initial_sidebar_state="auto")

# --- 2. CSS STYLING ---
st.markdown("""
<style>
    /* 1. APP COLORS */
    .stApp { background-color: #eaeded; }
    
    /* 2. HEADER FIX (Crucial for Mobile) */
    /* We hide the 'Deploy' button but KEEP the Sidebar Toggle Button visible */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: visible; background-color: transparent;} /* Must be visible for mobile menu! */

    /* 3. TOP BAR STYLING */
    .top-bar {
        background-color: #232f3e;
        padding: 15px;
        color: white;
        text-align: center;
        font-size: 24px;
        font-weight: bold;
        /* Adjust margins to sit nicely below the mobile menu icon */
        margin-top: -20px; 
        margin-left: -5rem;
        margin-right: -5rem;
        margin-bottom: 20px;
    }

    /* 4. SIDEBAR STYLING */
    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #ddd;
    }
    
    /* Style Sidebar Buttons to look like Links */
    section[data-testid="stSidebar"] .stButton button {
        background-color: transparent;
        border: none;
        color: #333;
        text-align: left;
        font-weight: 500;
        border-bottom: 1px solid #f0f0f0;
        border-radius: 0;
        padding: 10px 5px;
        width: 100%;
    }
    section[data-testid="stSidebar"] .stButton button:hover {
        background-color: #f8f9fa;
        color: #e47911; /* Amazon Orange highlight */
        padding-left: 15px; /* Slide animation */
        border-color: #e47911;
    }

    /* 5. MAIN AREA BUTTONS */
    .main .stButton button {
        background-color: #ffd814;
        border: 1px solid #fcd200;
        border-radius: 20px;
        color: #0F1111;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. HELPER FUNCTIONS ---
@st.cache_data
def get_thumbnail_base64(path):
    try:
        img = Image.open(path)
        img.thumbnail((400, 400)) 
        buffered = BytesIO()
        img.save(buffered, format="JPEG", quality=80)
        encoded = base64.b64encode(buffered.getvalue()).decode()
        return f"data:image/jpeg;base64,{encoded}"
    except:
        return None

@st.cache_data(show_spinner=False)
def load_data(base_folder):
    product_map = {}
    if os.path.exists(base_folder):
        for root, dirs, files in os.walk(base_folder):
            image_files = [f for f in files if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            if image_files:
                path_parts = os.path.relpath(root, base_folder).split(os.sep)
                if len(path_parts) >= 3:
                    main_cat = path_parts[0]
                    sub_cat = path_parts[1]
                    prod_name = path_parts[2]
                elif len(path_parts) == 2:
                    main_cat = path_parts[0]
                    sub_cat = "General"
                    prod_name = path_parts[1]
                else:
                    main_cat = "Uncategorized"
                    sub_cat = "General"
                    prod_name = os.path.basename(root)

                if prod_name not in product_map:
                    product_map[prod_name] = {
                        "main_category": main_cat,
                        "sub_category": sub_cat,
                        "images": [],
                        "cover_base64": None
                    }
                full_paths = [os.path.join(root, img) for img in image_files]
                product_map[prod_name]["images"].extend(full_paths)
                
                if product_map[prod_name]["cover_base64"] is None:
                    product_map[prod_name]["cover_base64"] = get_thumbnail_base64(full_paths[0])
    return product_map

products_data = load_data("images")

# --- 4. STATE MANAGEMENT ---
if "selected_product" not in st.session_state: st.session_state.selected_product = None
if "filter_cat" not in st.session_state: st.session_state.filter_cat = "All"
if "filter_sub" not in st.session_state: st.session_state.filter_sub = None

# --- 5. THE SIDEBAR (Mobile Menu) ---
with st.sidebar:
    st.markdown("### 📦 Departments")
    
    # Home Button
    if st.button("🏠 Home / All Products"):
        st.session_state.filter_cat = "All"
        st.session_state.filter_sub = None
        st.session_state.selected_product = None
        st.rerun()

    # Dynamic Menu
    if products_data:
        unique_main_cats = sorted(list(set([d["main_category"] for d in products_data.values()])))
        
        for main_cat in unique_main_cats:
            # Expander acts like a Dropdown Menu in the sidebar
            with st.expander(main_cat, expanded=False):
                
                if st.button(f"All {main_cat}", key=f"side_all_{main_cat}"):
                    st.session_state.filter_cat = main_cat
                    st.session_state.filter_sub = None
                    st.session_state.selected_product = None
                    st.rerun()
                
                subs = sorted(list(set([d["sub_category"] for d in products_data.values() if d["main_category"] == main_cat])))
                for sub in subs:
                    if st.button(f"• {sub}", key=f"side_{main_cat}_{sub}"):
                        st.session_state.filter_cat = main_cat
                        st.session_state.filter_sub = sub
                        st.session_state.selected_product = None
                        st.rerun()

# --- 6. MAIN CONTENT AREA ---

# Top Header
st.markdown('<div class="top-bar">DAKWOOD STORE</div>', unsafe_allow_html=True)

# Search Bar
col1, col2, col3 = st.columns([1, 6, 1])
with col2:
    search_query = st.text_input("🔍 Search...", placeholder="Search for sofas, beds...")

if search_query:
    st.session_state.filter_cat = "All" 

# === DISPLAY LOGIC ===
if st.session_state.selected_product:
    # --- PRODUCT DETAIL ---
    product_name = st.session_state.selected_product
    details = products_data.get(product_name)
    
    if details:
        if st.button("⬅ Back to Results"):
            st.session_state.selected_product = None
            st.rerun()
        st.markdown("---")
        
        c1, c2 = st.columns([1.5, 1])
        with c1:
            ic = st.columns(2)
            for idx, img in enumerate(details['images']):
                with ic[idx%2]: st.image(img, use_container_width=True)
        with c2:
            st.title(product_name)
            st.caption(f"{details['main_category']} > {details['sub_category']}")
            st.info("In Stock. Ready to Ship.")
            st.button("Add to Order")
    else:
        st.session_state.selected_product = None
        st.rerun()

else:
    # --- GALLERY GRID ---
    
    # Title showing current filter
    if st.session_state.filter_cat == "All":
        st.subheader("All Products")
    else:
        current_view = st.session_state.filter_cat
        if st.session_state.filter_sub:
            current_view += f" > {st.session_state.filter_sub}"
        st.subheader(current_view)

    # Filter Data
    visible_products = {}
    for p_name, p_info in products_data.items():
        if search_query:
            if search_query.lower() in p_name.lower():
                visible_products[p_name] = p_info
            continue
        
        if st.session_state.filter_cat != "All" and p_info["main_category"] != st.session_state.filter_cat:
            continue
        if st.session_state.filter_sub and p_info["sub_category"] != st.session_state.filter_sub:
            continue
        visible_products[p_name] = p_info

    # Render Grid
    names_list = []
    images_list = []
    for p_name, p_info in visible_products.items():
        if p_info["cover_base64"]:
            names_list.append(p_name)
            images_list.append(p_info["cover_base64"])
            
    if images_list:
        idx = clickable_images(
            paths=images_list,
            titles=names_list,
            div_style={"display": "flex", "flex-wrap": "wrap", "gap": "20px", "justify-content": "center", "padding": "10px"},
            img_style={
                "cursor": "pointer", "height": "200px", "width": "250px", 
                "object-fit": "contain", "background-color": "white", 
                "border": "1px solid #ddd", "border-radius": "8px", "padding": "10px",
                "box-shadow": "0 2px 5px rgba(0,0,0,0.05)"
            }
        )
        if idx > -1:
            st.session_state.selected_product = names_list[idx]
            st.rerun()
    else:
        st.info("No products found.")