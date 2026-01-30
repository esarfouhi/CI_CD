import requests

headers = {'Authorization': 'Bearer rnd_mAPXV0eJphzFTPuZtIgPysalvb53'}
response = requests.get('https://api.render.com/v1/owners', headers=headers)
data = response.json()

print("=" * 50)
print("VOS COMPTES RENDER")
print("=" * 50)
print()

for i, item in enumerate(data, 1):
    owner = item['owner']
    print(f"{i}. Owner ID: {owner['id']}")
    print(f"   Name: {owner['name']}")
    print(f"   Email: {owner['email']}")
    print()

print("=" * 50)
print(f"Total: {len(data)} compte(s)")
print("=" * 50)
