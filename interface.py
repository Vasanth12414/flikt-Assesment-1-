import streamlit as st
import requests
import base64

st.set_page_config(
    page_title="Document AI Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Intelligent Document AI")
st.markdown("Upload documents for AI-powered analysis")

BACKEND_URL = "http://localhost:5000/api/analyze"

def analyze_document(uploaded_file):
    try:
        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
        response = requests.post(BACKEND_URL, files=files, timeout=30)
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Backend error: {response.json().get('error', 'Unknown error')}")
            return None
    except Exception as e:
        st.error(f"Connection error: {str(e)}")
        return None

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Upload Document")
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['pdf', 'jpg', 'jpeg', 'png'],
        help="Supported formats: PDF, JPG, PNG, JPEG"
    )
    
    if uploaded_file is not None:
        st.success(f"File uploaded: {uploaded_file.name}")
        
        if st.button("Analyze Document", type="primary"):
            with st.spinner("Analyzing document..."):
                result = analyze_document(uploaded_file)
                
            if result:
                st.session_state.result = result

with col2:
    if 'result' in st.session_state:
        result = st.session_state.result
        
        st.subheader("Analysis Results")
        
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Document Type", result['document_type'].upper())
        with col_b:
            st.metric("Confidence", f"{result['confidence_score']}")
        with col_c:
            st.metric("Decision", result['decision'])
        
        st.subheader("Extracted Information")
        
        if result['document_type'] == "invoice":
            fields = [
                ("Invoice Number", "invoice_no"),
                ("Total Amount", "total_amount"), 
                ("Vendor", "vendor"),
                ("Date", "date")
            ]
        elif result['document_type'] == "resume":
            fields = [
                ("Name", "name"),
                ("Email", "email"),
                ("Phone", "phone_number"),
                ("Skills", "skills"),
                ("Experience", "experience")
            ]
        elif result['document_type'] == "report":
            fields = [
                ("Title", "title"),
                ("Author", "author"),
                ("Abstract", "abstract"),
                ("Findings", "findings"),
                ("Recommendations", "recommendations")
            ]
        else:
            st.info("Document type not recognized")
            fields = []
        
        for display_name, field_key in fields:
            value = result['fields_extracted'].get(field_key, "Not found")
            st.write(f"**{display_name}:** {value}")
        
        if result.get('explainability_map'):
            st.subheader("Document Analysis Map")
            try:
                # Handle base64 image
                if result['explainability_map'].startswith('data:image'):
                    heatmap_data = result['explainability_map'].split(',')[1]
                    st.image(base64.b64decode(heatmap_data))
                else:
                    st.image(result['explainability_map'])
            except Exception as e:
                st.warning(f"Could not display heatmap: {e}")
        
        st.subheader("Raw JSON Output")
        st.json(result)
    
    else:
        st.info("👆 Upload a document and click 'Analyze Document' to see results here")
        
        st.markdown("""
        ### Supported Document Types:
        
        **📄 Invoices**
        - Extract invoice numbers, amounts, vendor info
        
        **👤 Resumes**  
        - Extract candidate information, skills, contact details
        
        **📊 Reports**
        - Analyze structure and extract key sections
        """)

if __name__ == "__main__":
    st.markdown("---")
    st.caption("Document AI System - Intelligent Document Processing")