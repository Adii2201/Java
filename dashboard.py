import streamlit as st
import pandas as pd
import json
import os
import csv

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Java Full-Stack LMS",
    page_icon="🎓",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS FOR BETTER STYLING
# --------------------------------------------------
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .phase-header {
        background: #e1e4e8;
        padding: 0.5rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .success-box {
        background: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #28a745;
    }
    .info-box {
        background: #d1ecf1;
        color: #0c5460;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #17a2b8;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HEADER SECTION
# --------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>🎓 Java Full-Stack Developer Program</h1>
    <p>Learning Foundation + Real Production-Level Project</p>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD DATA WITH PROPER ERROR HANDLING
# --------------------------------------------------
@st.cache_data
def load_learning_data():
    """Load learning CSV with proper error handling"""
    try:
        # Define expected columns for learning data
        learning_columns = ['Day', 'Phase', 'Module', 'Topic', 'Skill_Level', 
                           'Duration_Min', 'Learning_Objective', 'Practice_Task', 
                           'Assignment', 'Resource_Link']
        
        # Try to read with different approaches
        try:
            # First attempt: normal read
            df = pd.read_csv("java_learning_plan.csv")
        except:
            try:
                # Second attempt: skip bad lines
                df = pd.read_csv("java_learning_plan.csv", on_bad_lines='skip')
            except:
                try:
                    # Third attempt: manual processing
                    df = process_csv_manually("java_learning_plan.csv", learning_columns)
                except:
                    # Final attempt: create empty dataframe
                    df = pd.DataFrame(columns=learning_columns)
        
        return df
    except Exception as e:
        st.error(f"Error loading learning data: {str(e)}")
        return pd.DataFrame()

@st.cache_data
def load_project_data():
    """Load project CSV with proper error handling"""
    try:
        # Define expected columns for project data
        project_columns = ['Day', 'Phase', 'Project_Phase', 'Focus_Area', 
                          'Objective', 'Deliverable']
        
        # Try to read with different approaches
        try:
            # First attempt: normal read
            df = pd.read_csv("java_project_plan.csv")
        except:
            try:
                # Second attempt: skip bad lines
                df = pd.read_csv("java_project_plan.csv", on_bad_lines='skip')
            except:
                try:
                    # Third attempt: manual processing
                    df = process_csv_manually("java_project_plan.csv", project_columns)
                except:
                    # Final attempt: create empty dataframe
                    df = pd.DataFrame(columns=project_columns)
        
        return df
    except Exception as e:
        st.error(f"Error loading project data: {str(e)}")
        return pd.DataFrame()

def process_csv_manually(file_path, expected_columns):
    """Manually process CSV to handle inconsistent rows"""
    data = []
    
    with open(file_path, 'r') as file:
        # Read all lines
        lines = file.readlines()
        
        # Process header (first line)
        header = lines[0].strip().split(',')
        
        # Process data rows
        for line in lines[1:]:
            # Handle quoted fields properly
            row = []
            in_quotes = False
            current_field = ""
            
            for char in line.strip():
                if char == '"' and not in_quotes:
                    in_quotes = True
                elif char == '"' and in_quotes:
                    in_quotes = False
                elif char == ',' and not in_quotes:
                    row.append(current_field)
                    current_field = ""
                else:
                    current_field += char
            
            # Add the last field
            row.append(current_field)
            
            # Ensure row has the same number of columns as header
            if len(row) > len(header):
                row = row[:len(header)]  # Truncate extra columns
            elif len(row) < len(header):
                row.extend([''] * (len(header) - len(row)))  # Pad missing columns
            
            data.append(row)
    
    # Create DataFrame
    df = pd.DataFrame(data, columns=header)
    
    # Rename columns if needed to match expected
    if len(df.columns) == len(expected_columns):
        df.columns = expected_columns
    
    return df

# Load the data
learning_df = load_learning_data()
project_df = load_project_data()

# Display data loading status
if learning_df.empty:
    st.warning("⚠️ Learning data could not be loaded. Please check your CSV file.")

if project_df.empty:
    st.warning("⚠️ Project data could not be loaded. Please check your CSV file.")

if learning_df.empty and project_df.empty:
    st.error("❌ No data could be loaded. Please ensure both CSV files exist and are properly formatted.")
    st.info("Expected files: 'java_learning_plan.csv' and 'java_project_plan.csv'")
    st.stop()

# --------------------------------------------------
# PROGRESS STORAGE
# --------------------------------------------------
PROGRESS_FILE = "progress.json"

def load_progress():
    """Load progress from JSON file"""
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, "r") as f:
                return set(json.load(f))
        except:
            return set()
    return set()

def save_progress(data):
    """Save progress to JSON file"""
    try:
        with open(PROGRESS_FILE, "w") as f:
            json.dump(list(data), f, indent=2)
    except Exception as e:
        st.error(f"Error saving progress: {str(e)}")

# Initialize session state
if "completed" not in st.session_state:
    st.session_state.completed = load_progress()

# --------------------------------------------------
# OVERALL TRACKER
# --------------------------------------------------
total_learning = len(learning_df) if not learning_df.empty else 0
total_project = len(project_df) if not project_df.empty else 0
total_program = total_learning + total_project

completed_count = len(st.session_state.completed)
overall_progress = round((completed_count / total_program) * 100, 1) if total_program > 0 else 0

# Progress tracker
st.subheader("📊 Program Completion Tracker")
progress_col1, progress_col2 = st.columns([3, 1])

with progress_col1:
    st.progress(overall_progress / 100)

with progress_col2:
    st.metric("Completed", f"{completed_count}/{total_program}")

st.markdown("---")

# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------
with st.sidebar:
    st.title("🎯 Navigation")
    
    if not learning_df.empty and not project_df.empty:
        section = st.radio(
            "Select Section",
            ["📘 Learning Program", "📕 Project Development"],
            index=0
        )
    elif not learning_df.empty:
        section = "📘 Learning Program"
        st.info("Showing only Learning section (Project data unavailable)")
    elif not project_df.empty:
        section = "📕 Project Development"
        st.info("Showing only Project section (Learning data unavailable)")
    else:
        st.error("No data available")
        st.stop()
    
    st.markdown("---")
    st.subheader("⚙️ Settings")
    
    if st.button("🔄 Reset All Progress", use_container_width=True):
        st.session_state.completed = set()
        save_progress(set())
        st.success("✅ Progress Reset Successfully")
        st.rerun()
    
    # Show quick stats in sidebar
    st.markdown("---")
    st.subheader("📈 Quick Stats")
    
    learning_done = len([x for x in st.session_state.completed if str(x).startswith("L")])
    project_done = len([x for x in st.session_state.completed if str(x).startswith("P")])
    
    if not learning_df.empty:
        st.info(f"📘 Learning: {learning_done}/{total_learning}")
    if not project_df.empty:
        st.info(f"📕 Project: {project_done}/{total_project}")

# ==================================================
# LEARNING SECTION
# ==================================================
if section == "📘 Learning Program" and not learning_df.empty:
    
    st.header("📘 30-Day Java Learning Foundation")
    st.caption("Build strong backend fundamentals before project execution.")
    
    # Add filters for learning section
    col1, col2, col3 = st.columns(3)
    with col1:
        if 'Module' in learning_df.columns:
            modules = ["All"] + sorted(learning_df['Module'].dropna().unique().tolist())
            selected_module = st.selectbox("Filter by Module", modules)
        else:
            selected_module = "All"
    
    with col2:
        if 'Skill_Level' in learning_df.columns:
            skill_levels = ["All"] + sorted(learning_df['Skill_Level'].dropna().unique().tolist())
            selected_level = st.selectbox("Filter by Skill Level", skill_levels)
        else:
            selected_level = "All"
    
    st.markdown("---")
    
    # Filter the dataframe
    filtered_df = learning_df.copy()
    if selected_module != "All" and 'Module' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['Module'] == selected_module]
    if selected_level != "All" and 'Skill_Level' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['Skill_Level'] == selected_level]
    
    # Display learning days
    for idx, row in filtered_df.iterrows():
        day_num = int(row['Day']) if pd.notna(row.get('Day')) else idx + 1
        key = f"L{day_num}"
        
        topic = row.get('Topic', 'No Topic') if pd.notna(row.get('Topic')) else 'No Topic'
        module = row.get('Module', 'General') if pd.notna(row.get('Module')) else 'General'
        
        with st.expander(f"📅 Day {day_num}: {topic} - {module}"):
            
            # Checkbox for completion
            col1, col2 = st.columns([1, 5])
            with col1:
                completed = st.checkbox(
                    "✓",
                    value=key in st.session_state.completed,
                    key=key,
                    label_visibility="collapsed"
                )
            
            with col2:
                if completed:
                    st.markdown('<div class="success-box">✅ Completed</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="info-box">⏳ Pending</div>', unsafe_allow_html=True)
            
            # Update completion status
            if completed:
                st.session_state.completed.add(key)
            else:
                st.session_state.completed.discard(key)
            
            save_progress(st.session_state.completed)
            
            # Learning details in columns
            det1, det2 = st.columns(2)
            
            with det1:
                st.markdown("**📚 Learning Details**")
                if pd.notna(row.get('Module')):
                    st.write(f"**Module:** {row['Module']}")
                if pd.notna(row.get('Skill_Level')):
                    st.write(f"**Skill Level:** `{row['Skill_Level']}`")
                if pd.notna(row.get('Duration_Min')):
                    st.write(f"**Duration:** ⏱️ {row['Duration_Min']} minutes")
            
            with det2:
                st.markdown("**🎯 Objectives**")
                if pd.notna(row.get('Learning_Objective')):
                    st.write(f"**Objective:** {row['Learning_Objective']}")
                if pd.notna(row.get('Practice_Task')):
                    st.write(f"**Practice:** {row['Practice_Task']}")
            
            # Assignment
            if pd.notna(row.get('Assignment')):
                st.markdown("**📝 Assignment**")
                st.info(row['Assignment'])
            
            # Resource link
            if pd.notna(row.get('Resource_Link')):
                st.markdown(f"🔗 [**Open Study Resource**]({row['Resource_Link']})")

# ==================================================
# PROJECT SECTION
# ==================================================
elif section == "📕 Project Development" and not project_df.empty:
    
    st.header("📕 15-Day Full-Stack Student Management System")
    st.caption("Build a production-ready Spring Boot + React application.")
    
    # Check if required columns exist
    if 'Project_Phase' in project_df.columns:
        # Group by Project Phase
        grouped = project_df.groupby("Project_Phase")
        
        for phase_name, phase_data in grouped:
            
            # Phase header
            st.markdown(f"""
            <div class="phase-header">
                <h3>🔹 {phase_name} Phase</h3>
            </div>
            """, unsafe_allow_html=True)
            
            # Display days in this phase
            for idx, row in phase_data.iterrows():
                day_num = int(row['Day']) if pd.notna(row.get('Day')) else idx + 1
                key = f"P{day_num}"
                
                focus_area = row.get('Focus_Area', 'Development Task') if pd.notna(row.get('Focus_Area')) else 'Development Task'
                
                with st.expander(f"📅 Day {day_num}: {focus_area}"):
                    
                    # Checkbox for completion
                    col1, col2 = st.columns([1, 5])
                    with col1:
                        completed = st.checkbox(
                            "✓",
                            value=key in st.session_state.completed,
                            key=key,
                            label_visibility="collapsed"
                        )
                    
                    with col2:
                        if completed:
                            st.markdown('<div class="success-box">✅ Completed</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="info-box">⏳ Pending</div>', unsafe_allow_html=True)
                    
                    # Update completion status
                    if completed:
                        st.session_state.completed.add(key)
                    else:
                        st.session_state.completed.discard(key)
                    
                    save_progress(st.session_state.completed)
                    
                    # Project details
                    if pd.notna(row.get('Objective')):
                        st.markdown("**🎯 Objective**")
                        st.write(row['Objective'])
                    
                    if pd.notna(row.get('Deliverable')):
                        st.markdown("**📦 Deliverable**")
                        st.success(row['Deliverable'])
                    
                    # Additional info
                    if pd.notna(row.get('Project_Phase')):
                        st.caption(f"Phase: {row['Project_Phase']}")
    else:
        st.warning("Project data format is incorrect. Expected 'Project_Phase' column.")
        
        # Alternative display if column doesn't exist
        for idx, row in project_df.iterrows():
            day_num = int(row['Day']) if pd.notna(row.get('Day')) else idx + 1
            key = f"P{day_num}"
            
            with st.expander(f"📅 Day {day_num}"):
                # Display all available columns
                for col in project_df.columns:
                    if pd.notna(row.get(col)):
                        st.write(f"**{col}:** {row[col]}")

# --------------------------------------------------
# CERTIFICATION STATUS
# --------------------------------------------------
st.markdown("---")
st.subheader("🏆 Certification Progress")

# Calculate completion
learning_done = len([x for x in st.session_state.completed if str(x).startswith("L")]) if not learning_df.empty else 0
project_done = len([x for x in st.session_state.completed if str(x).startswith("P")]) if not project_df.empty else 0

# Create columns for certification status
cert_col1, cert_col2, cert_col3 = st.columns([1, 2, 1])

with cert_col2:
    if ((learning_df.empty or learning_done == total_learning) and 
        (project_df.empty or project_done == total_project) and 
        total_program > 0 and 
        ((not learning_df.empty and learning_done == total_learning) or learning_df.empty) and
        ((not project_df.empty and project_done == total_project) or project_df.empty)):
        
        st.balloons()
        st.success("""
        ### 🎉 CONGRATULATIONS!
        
        You have successfully completed the Java Full-Stack Program!
        
        **You are now a certified Java Full-Stack Developer!** 🚀
        """)
        
        # Download certificate button
        st.download_button(
            label="📜 Download Certificate",
            data="Certificate of Completion - Java Full-Stack Developer Program\n\n"
                 f"Completed on: {pd.Timestamp.now().strftime('%Y-%m-%d')}\n"
                 f"Learning Days: {learning_done}/{total_learning}\n"
                 f"Project Days: {project_done}/{total_project}",
            file_name="java_certificate.txt",
            mime="text/plain",
            use_container_width=True
        )
    else:
        remaining_learning = total_learning - learning_done if not learning_df.empty else 0
        remaining_project = total_project - project_done if not project_df.empty else 0
        
        st.info(f"""
        ### 📍 Progress to Certification
        
        {f"- **Learning:** {learning_done}/{total_learning} completed" if not learning_df.empty else ""}
        {f"- **Project:** {project_done}/{total_project} completed" if not project_df.empty else ""}
        - **Overall:** {overall_progress}% complete
        
        {f"📚 Complete {remaining_learning} more learning days" if remaining_learning > 0 else ""}
        {f" and " if remaining_learning > 0 and remaining_project > 0 else ""}
        {f"🛠️ Complete {remaining_project} more project days" if remaining_project > 0 else ""}
        
        Keep going! You're making great progress! 💪
        """)

# --------------------------------------------------
# SUMMARY DASHBOARD
# --------------------------------------------------
st.markdown("---")
st.subheader("📊 Progress Dashboard")

# Create metrics row
cols = st.columns(4)
metric_idx = 0

if not learning_df.empty:
    with cols[metric_idx]:
        st.metric(
            "Learning Progress",
            f"{learning_done}/{total_learning}",
            f"{round((learning_done/total_learning)*100 if total_learning>0 else 0, 1)}%"
        )
    metric_idx += 1

if not project_df.empty:
    with cols[metric_idx]:
        st.metric(
            "Project Progress",
            f"{project_done}/{total_project}",
            f"{round((project_done/total_project)*100 if total_project>0 else 0, 1)}%"
        )
    metric_idx += 1

with cols[metric_idx]:
    st.metric(
        "Overall Progress",
        f"{overall_progress}%",
        None
    )
metric_idx += 1

with cols[metric_idx]:
    days_left = total_program - completed_count
    st.metric(
        "Days Remaining",
        days_left,
        None
    )

# Recent activity (last 5 completed items)
st.markdown("---")
st.subheader("🕒 Recent Activity")

recent_completions = sorted(list(st.session_state.completed), reverse=True)[:5]
if recent_completions:
    for item in recent_completions:
        if item.startswith("L"):
            day_num = item[1:]
            st.write(f"✅ Completed Learning Day {day_num}")
        elif item.startswith("P"):
            day_num = item[1:]
            st.write(f"✅ Completed Project Day {day_num}")
else:
    st.info("No completed days yet. Start your journey today!")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; padding: 1rem;'>
    <p>Professional EduTech LMS | Structured Development System 🚀</p>
    <p style='font-size: 0.8rem;'>© 2024 Java Full-Stack Developer Program</p>
</div>
""", unsafe_allow_html=True)

# Save progress on every rerun
save_progress(st.session_state.completed)