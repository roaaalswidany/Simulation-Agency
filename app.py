import streamlit as st
import pandas as pd
import plotly.express as px

# ---------- إعداد الصفحة ----------
st.set_page_config(page_title="Simulation Agency", layout="wide")
st.title("Modeling and Simulation Agency Platform")

# ---------- دالة مساعدة: تشغيل المحاكاة ----------
def run_sim(params):
    """تشغيل نموذج SIR وإعادة DataFrame."""
    from simulation import run_simulation
    df = run_simulation(
        N=params["population"],
        I0=params.get("I0", 1),
        R0=params.get("R0", 0),
        beta=params["beta"],
        gamma=params["gamma"],
        days=params.get("days", 150)
    )
    return df

# ---------- session_state initializations ----------
if "projects" not in st.session_state:
    st.session_state.projects = []          # قائمة المشاريع
if "current_project" not in st.session_state:
    st.session_state.current_project = None # المشروع المحدد حالياً
if "sim_df" not in st.session_state:
    st.session_state.sim_df = None          # نتائج المحاكاة

# ---------- القائمة الجانبية ----------
menu = st.sidebar.radio("Menu", ["New Request (Client)", "Projects (Expert)", "About"])

# ========== تبويب العميل ==========
if menu == "New Request (Client)":
    st.header("Request a New Simulation")
    with st.form("sim_form"):
        client_name = st.text_input("Your Name")
        
        sim_type = st.selectbox("Simulation Type", ["Epidemic Spread (SIR)"])
        population = st.number_input("Population", value=1000, min_value=10)
        beta = st.slider("Infection Rate (β)", 0.0, 1.0, 0.3)
        gamma = st.slider("Recovery Rate (γ)", 0.0, 1.0, 0.1)
        days = st.slider("Simulation Duration (Days)", 30, 300, 100)
        submitted = st.form_submit_button("Submit Request")

    if submitted:
        # إنشاء كائن المشروع
        new_project = {
            "id": len(st.session_state.projects) + 1,
            "client": client_name if client_name else "Anonymous",
            "type": sim_type,
            "params": {
                "population": population,
                "beta": beta,
                "gamma": gamma,
                "days": days
            },
            "status": "pending"  # pending, running, completed
        }
        st.session_state.projects.append(new_project)
        st.success(f"Request submitted successfully! Project ID: {new_project['id']}. "
                    f"Go to 'Projects (Expert)' to run simulation.")

# ========== تبويب الخبير ==========
elif menu == "Projects (Expert)":
    st.header("Incoming Projects")

    if len(st.session_state.projects) == 0:
        st.info("No projects yet. Submit a request from the 'New Request' tab.")
    else:
        # عرض قائمة المشاريع للاختيار
        project_options = [f"Project {p['id']} - {p['client']} ({p['type']})"
                            for p in st.session_state.projects]
        selected_label = st.selectbox("Select a project:", project_options)

        # استخراج الفهرس المختار
        selected_index = project_options.index(selected_label)
        project = st.session_state.projects[selected_index]

        # عرض تفاصيل المشروع المختار
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"Client: {project['client']}")
            st.markdown(f"Type: {project['type']}")
            st.markdown(f"Status: {project['status']}")
        with col2:
            st.json(project["params"])

        # زر تشغيل المحاكاة لهذا المشروع
        if st.button("▶️ Run Simulation"):
            with st.spinner("Running the model..."):
                df = run_sim(project["params"])
                # تحديث حالة المشروع
                st.session_state.projects[selected_index]["status"] = "completed"
                st.session_state.current_project = project
                st.session_state.sim_df = df
            st.success("Simulation completed!")
            st.rerun()  # إعادة تشغيل لعرض النتائج مباشرة
            # عرض النتائج إذا كانت موجودة وتخص المشروع الحالي
        if (st.session_state.sim_df is not None
            and st.session_state.current_project is not None
            and st.session_state.current_project["id"] == project["id"]):

            df = st.session_state.sim_df
            st.subheader("Results & Animation")

            # تحويل البيانات للرسم المتحرك
            df_melt = df.melt(id_vars=["day"],
                                value_vars=["susceptible", "infected", "recovered"],
                                var_name="Group", value_name="Count")

            # رسم متحرك
            fig = px.line(df_melt, x="day", y="Count", color="Group",
                            animation_frame="day", animation_group="Group",
                            range_y=[0, project["params"]["population"]],
                            title=f"Project {project['id']} - Group Evolution Over Time",
                            labels={"day": "Day"})
            fig.update_layout(updatemenus=[{
                "type": "buttons",
                "showactive": False,
                "buttons": [{
                    "label": "▶️ Play",
                    "method": "animate",
                    "args": [None, {"frame": {"duration": 50, "redraw": True},
                                    "fromcurrent": True}]
                }, {
                    "label": "⏸️ Pause",
                    "method": "animate",
                    "args": [[None], {"frame": {"duration": 0, "redraw": False},
                                        "mode": "immediate"}]
                }]
            }])
            st.plotly_chart(fig, use_container_width=True)

            # تحميل CSV
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Download Results CSV", csv, f"project_{project['id']}_results.csv")

# ========== تبويب حول ==========
elif menu == "About":
    st.header("About the System")
    st.markdown("""
    This platform is built entirely with Python, using:
    - Streamlit for the interface
    - Plotly for animated charts
    - A built-in SIR model as an example (easily replaceable)
    
    How to use:
    1. The client submits a request in the first tab.
    2. The expert goes to the Projects tab, selects a project, and clicks "Run Simulation".
    3. An animated chart appears, showing the evolution of groups over time.
    4. Results can be downloaded as CSV.
    """)