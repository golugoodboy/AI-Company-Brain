import requests


base_url = "http://127.0.0.1:8000"

def login(username, password):

    data = {
        "username": username,
        "password": password
    }

    response = requests.post(
        f"{base_url}/login",
        json=data
    )

    return response.json()



def send_message(session_id,message,token):
    data = {
        "message" : message,
        "session_id" : session_id
    }

    headers = {
        "Authorization" : f"Bearer {token}"
    }

    response = requests.post(f"{base_url}/chat", json=data, headers=headers)

    if response.status_code == 200:
        return response.json()
    else:
        return {"error" : response.text}


def get_history(session_id):
    response = requests.get(f"{base_url}/chat/history/{session_id}")

    if response.status_code == 200:
        return response.json()
    else:
        return f"Error: {response.status_code}\n{response.text}"


def get_session():
    response = requests.get(f"{base_url}/sessions")

    if response.status_code == 200:
        return response.json()
    else:
        return f"Error: {response.status_code}\n{response.text}"


def upload_documents(file):
    """upload documents to the server"""

    files = {
        "file" : (file.name, file, file.type)
    } 

    response = requests.post(f"{base_url}/upload", files=files)

    if response.status_code == 200:
        return response.json()
    else:
        return f"Error: {response.status_code}\n{response.text}"



def get_documents():
    response = requests.get(f"{base_url}/documents")

    if response.status_code == 200:
        return response.json()
    else:
        return f"Error: {response.status_code}\n{response.text}"



def get_header(token):

    return {
        "Authorization" : f"Bearer{token}"
    }


def create_session():

    response = requests.post(f"{base_url}/new_session")

    if response.status_code == 200:
        return response.json()
    else:
        return f"Error: {response.status_code}\n{response.text}"


def delete_session(session_id):
    response = requests.delete(f"{base_url}/delete_session/{session_id}")
    if response.status_code == 200:
        return response.json()
    else:
        return f"Error: {response.status_code}\n{response.text}"



#update title
def update_title(session_id, title):
    response = requests.put(f"{base_url}/update_title/{session_id}", json={"title": title})
    if response.status_code == 200:
        return response.json()
    else:
        return f"Error: {response.status_code}\n{response.text}"


#streaming process
def stream_message(session_id, message, token):
    data = {
        "message" : message,
        "session_id" : session_id
    }

    headers = {
        "Authorization" : f"Bearer {token}"
    }

    response = requests.post(f"{base_url}/chat", json=data, headers=headers, stream=True)

    return response



    