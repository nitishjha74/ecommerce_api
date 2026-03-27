from background_task import background

@background(schedule=5)
def send_forget_password_mail(message):
    print(f"Executing background task with message: {message}")