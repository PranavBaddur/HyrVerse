from app import create_app

app = create_app()

if __name__ == "__main__":
    # Disable the reloader to avoid WinError 10038 on Windows
    app.run(debug=True, use_reloader=False)
