import streamlit as st
import pandas as pd
import re
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
from langchain_core.output_parsers import JsonOutputParser
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file
# -------------------------------
# Page Configuration
# -------------------------------
st.set_page_config(
    page_title="Financial Data Extractor",
    page_icon="💰",
    layout="centered"
)

# -------------------------------
# Title
# -------------------------------
st.title("💰 Financial Data Extractor")

st.write(
    "Enter a financial paragraph below. The application will extract key financial information such as amounts, percentages, and dates."
)

# -------------------------------
# Input Text Box
# -------------------------------
user_input = st.text_area(
    "Enter Financial Paragraph",
    height=200,
    placeholder="Example: The company reported revenue of $5 million in 2023 with a profit margin of 18%."
)

# -------------------------------
# Function to Extract Financial Data
# -------------------------------
def extract_financial_data(text):
    
    results = {
        "Monetary Values": [],
        "Percentages": [],
        "Dates/Years": []
    }

    # Regex patterns
    money_pattern = r'[\$₹€£]\s?\d+(?:,\d{3})*(?:\.\d+)?'
    percent_pattern = r'\d+(?:\.\d+)?%'
    year_pattern = r'\b(19|20)\d{2}\b'

    results["Monetary Values"] = re.findall(money_pattern, text)
    results["Percentages"] = re.findall(percent_pattern, text)
    results["Dates/Years"] = re.findall(year_pattern, text)

    return results

# -------------------------------
# Submit Button
# -------------------------------
if st.button("Submit"):

    try:

        # Validate input
        if not user_input.strip():
            st.warning("⚠️ Please enter a paragraph before clicking Submit.")
        else:
            llm = ChatGroq(model="llama-3.1-8b-instant", temperature=1.8)
            prompt = """
                    from the below news article, extract revenue and eps in json format containing the following keys: 'revenue_actual',revenue_expected','eps_actual','eps_expected'. and the values should follow the unit system. only return the json format not preamble.
                    Article: {article}
                    """
            prompt_template = PromptTemplate.from_template(prompt)

            chain = prompt_template|llm
            response = chain.invoke({"article": user_input})

            parser = JsonOutputParser()
            extracted_data = parser.parse(response.content)
            print(extracted_data)

            df = pd.DataFrame(extracted_data.items(),columns=["Financial Metric","Value"])

            # Display results
            st.success("✅ Extraction Completed")

            st.subheader("Extracted Financial Information")

            if df.empty:
                st.info("No financial data found in the given paragraph.")
            else:
                st.dataframe(df, use_container_width=True)

    except Exception as e:
        st.error("❌ An error occurred while processing the text.")
        st.exception(e)

# -------------------------------
# Footer
# -------------------------------
st.markdown("---")
st.caption("Financial Data Extractor | Streamlit Application")