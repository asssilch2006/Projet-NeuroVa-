from app import create_app

app = create_app()

if __name__ == "__main__":
    # Werkzeug reloader can crash on Windows with WinError 10038 during reload.
    # Disable it for stable dev runs; restart manually when needed.
    app.run(debug=True, use_reloader=False)

