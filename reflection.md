AI was a great help throughout this project. It helped me build key features like TF-IDF semantic search which matter because they show relevant product which makes the task of searching convineint.

The shop owner also gets aware of which products sell the most. That way they know which items to stock first and can run the shop better and maximise the profits.

It also helped me bring the whole project into three clean modules named app.py and analysis.py and tfidf.py. Setting up the .env file and .gitignore was another important part and AI guided me through that too.This ensured that my file was secure along with my API KEYS 


I ran into a few problems along the way.

Reorder levels - In data.csv the units_sold and current_stock columns were not producing the reorder levels correctly.
Permission error - I learned that to update the data dynamically I have to close the file where the sheet is open. Otherwise it throws a permission error.
Data types - Some columns were set to int and I had to change them to float.
Gemini API - Most of my time went into debugging the setup. I had used Gemini 2.5 Flash which is no longer supported so I switched to Gemini Flash 3.5.
Missing input - AI also forgot to pass the editor input to st.data_editor which I had to fix myself.

Overall I learned a lot from this project. The field work was great and I loved talking to the shop owner. It felt good to use my AI skills to help someone with a real problem and make their work easier.

