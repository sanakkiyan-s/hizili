import requests


def send_push_notification(token, title, body, data=None):
    server_key = ""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"key={server_key}",
    }
    payload = {
        "to": token,
        "notification": {
            "title": title,
            "body": body,
        },
        "data": data or {},
    }

    response = requests.post("https://fcm.googleapis.com/fcm/send", json=payload, headers=headers)
    return response.json()
