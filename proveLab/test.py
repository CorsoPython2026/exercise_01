import requests

def crea_snapshot():
    url = "https://api.brightdata.com/datasets/v3/trigger"
    headers = {
        "Authorization": "Bearer 890690329fcdf0a59b668e2fc0682aef95ec443356183fd620c819ad9d823f9e",
        "Content-Type": "application/json",
    }
    params = {
        "dataset_id": "gd_luzfs1dn2oa0teb81",
        "include_errors": "true",
        "limit_multiple_results": "4",
    }
    data = [
        {"url":"https://www.google.com/maps/place/Waterfront+Botanical+Gardens/@38.2630366,-85.7288454,15z/data=!4m8!3m7!1s0x8869731e16a7bdbd:0x2f5d238fefed7ca1!8m2!3d38.2632837!4d-85.7239738!9m1!1b1!16s%2Fg%2F11c709xzzx?hl=en&entry=ttu","days_limit":18},
        {"url":"https://www.google.com/maps/place/Crash+Champions+Collision+Repair+Southwest+Freeway/@29.6665614,-95.5500391,17z/data=!4m8!3m7!1s0x8640e81b678a64ab:0xe6412a1e06fae48!8m2!3d29.6665614!4d-95.5500391!9m1!1b1!16s%2Fg%2F1txy2r0t?hl=en&entry=ttu","days_limit":9},
    ]

    response = requests.post(url, headers=headers, params=params, json=data)
    print(response.json())
    

API_KEY = 'YOUR_API_KEY'
SNAPSHOT_ID = 'YOUR_SNAPSHOT_ID'

headers = {
    'Authorization': f'Bearer {API_KEY}',
}

# Get snapshot status
status_url = f'https://api.brightdata.com/webarchive/dump/{SNAPSHOT_ID}'
response = requests.get(status_url, headers=headers)
print(response.json())




headers = {
    'Authorization': f'Bearer {API_KEY}',
}

response = requests.get(DOWNLOAD_URL, headers=headers)
with open('snapshot_data.json', 'wb') as f:
    f.write(response.content)
print("Snapshot data downloaded!")
