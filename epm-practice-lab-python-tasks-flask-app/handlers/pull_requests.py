import os
import requests

TOKEN = os.getenv("TOKEN")
# Token yoksa da çalışsın diye, yoksa boş dict veriyoruz
HEADERS = {"Authorization": f"token {TOKEN}"} if TOKEN else {}

def get_pull_requests(state):
    """
    GitHub'dan boto3 reposunun pull requestlerini çeker.

    Dönen örnek:
    [
        {"title": "Add useful stuff", "num": 56, "link": "https://github.com/boto/boto3/pull/56"},
        {"title": "Fix something", "num": 57, "link": "https://github.com/boto/boto3/pull/57"},
    ]
    """

    url = "https://api.github.com/repos/boto/boto3/pulls"

    params = {
        "state": state,     # open / closed
        "per_page": 100,    # istenen parametre
    }

    # GitHub API çağrısı
    response = requests.get(url, headers=HEADERS, params=params)
    response.raise_for_status()  # Hata varsa exception fırlatsın

    data = response.json()

    pull_requests = []
    for pr in data:
        pull_requests.append(
            {
                "title": pr.get("title"),
                "num": pr.get("number"),
                "link": pr.get("html_url"),
            }
        )

    return pull_requests

