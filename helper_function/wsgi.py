from helper_function.scheduler import app, schedule_daily_email_check

schedule_daily_email_check()

if __name__ == "__main__":
    app.run(debug=True)
