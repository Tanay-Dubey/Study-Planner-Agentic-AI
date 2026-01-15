Multi-Agent Study Planner for OTH Amberg-Weiden
========================================

How to Run the Application


1. Install Requirements
-----------------------
Open your terminal in this folder and install the necessary libraries:

    pip install -r requirements.txt

2. Build the Database
---------------------
To parse the PDFs and create the database. Run these two scripts in order:

First, extract data from the PDFs:
    
    python "Building Database/prepare_data.py"

Second, create the search engine (vector database):

    python "Building Database/build_index.py"

3. Start the App
----------------
Now you can launch the study planner!

    streamlit run app.py

The app should open in your browser.
