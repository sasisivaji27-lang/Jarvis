#!/bin/bash
cd "$(dirname "$0")"

# Start wake word listener in background
python3 listener.py &
LISTENER_PID=$!

# Start Streamlit
python3 -m streamlit run app.py --server.port 8501 --server.headless true

# When Streamlit exits, kill listener too
kill $LISTENER_PID 2>/dev/null
