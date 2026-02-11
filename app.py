import streamlit as st
import pandas as pd
import json
import os

st.set_page_config(page_title="Jarvis Mission Control", layout="wide")

def load_data():
    try:
        with open('data/tasks.json', 'r') as f:
            tasks = pd.DataFrame(json.load(f))
        with open('data/projects.json', 'r') as f:
            projects = pd.DataFrame(json.load(f))
        return tasks, projects
    except Exception as e:
        st.error(f"Failed to load data: {e}")
        return None, None

tasks, projects = load_data()

if tasks is not None:
    st.sidebar.title("🚀 Navigation")
    page = st.sidebar.radio("Go to", ["Dashboard Summary", "Interactive Explorer"])

    if page == "Dashboard Summary":
        st.title("🛰️ Mission Control Summary")
        
        # Metrics
        col1, col2, col3 = st.columns(3)
        col1.metric("Ongoing Tasks", len(tasks[tasks['status'] == 'Ongoing']))
        col2.metric("Pending Actions", len(tasks[tasks['status'] == 'Action']))
        col3.metric("Active Projects", len(projects))

        st.divider()

        # Ongoing Section
        ongoing = tasks[tasks['status'] == 'Ongoing']
        if not ongoing.empty:
            st.subheader("🟢 Active Operations")
            for _, task in ongoing.iterrows():
                with st.container():
                    st.markdown(f"### {task['name']}")
                    st.caption(f"{task['project_name']} | Priority: {task['priority']}")
                    st.info(f"**Next Step:** {task['next_step']}")
        
        # Priority Actions
        st.subheader("📋 Priority Actions")
        actions = tasks[tasks['status'] == 'Action'].copy()
        # Sort by priority
        priority_map = {'High': 0, 'Medium': 1, 'Low': 2}
        actions['p_val'] = actions['priority'].map(priority_map)
        actions = actions.sort_values('p_val')
        
        for _, task in actions.head(5).iterrows():
            with st.expander(f"{task['priority']} | {task['name']}"):
                st.write(f"**Goal:** {task['goal']}")
                st.write(f"**Project:** {task['project_name']}")
                st.write(f"**Autonomy:** {task['autonomy_level']}")

    else:
        st.title("🔍 Interactive Explorer")
        
        tab1, tab2 = st.tabs(["Tasks Database", "Projects Database"])
        
        with tab1:
            st.subheader("Full Tasks Table")
            # Filters
            cols = st.columns(3)
            f_status = cols[0].multiselect("Status", tasks['status'].unique(), default=tasks['status'].unique())
            f_priority = cols[1].multiselect("Priority", tasks['priority'].unique(), default=tasks['priority'].unique())
            f_project = cols[2].multiselect("Project", tasks['project_name'].unique(), default=tasks['project_name'].unique())
            
            filtered_tasks = tasks[
                (tasks['status'].isin(f_status)) & 
                (tasks['priority'].isin(f_priority)) & 
                (tasks['project_name'].isin(f_project))
            ]
            
            st.dataframe(filtered_tasks, use_container_width=True, hide_index=True)

        with tab2:
            st.subheader("Full Projects Table")
            st.dataframe(projects, use_container_width=True, hide_index=True)

else:
    st.warning("Data satellite not found. Please ensure JSON files are present in the data/ directory.")
