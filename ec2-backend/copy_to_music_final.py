import boto3

dynamodb = boto3.resource("dynamodb", region_name="us-east-1")

OLD_TABLE = "music"
NEW_TABLE = "music-final"

old_table = dynamodb.Table(OLD_TABLE)
new_table = dynamodb.Table(NEW_TABLE)

def scan_all(table):
    items = []
    response = table.scan()
    items.extend(response.get("Items", []))

    while "LastEvaluatedKey" in response:
        response = table.scan(ExclusiveStartKey=response["LastEvaluatedKey"])
        items.extend(response.get("Items", []))

    return items

items = scan_all(old_table)

print("Songs found in old table:", len(items))

inserted = 0

for item in items:
    title = item.get("title") or item.get("Title")
    artist = item.get("artist") or item.get("Artist")
    album = item.get("album") or item.get("Album")
    year = item.get("year") or item.get("Year")
    img_url = item.get("img_url") or item.get("image_url") or item.get("Image_URL")

    if not title or not artist or not year:
        print("Skipping missing item:", item)
        continue

    song_id = f"{title}#{year}"

    new_item = {
        "artist": str(artist),
        "song_id": str(song_id),
        "title": str(title),
        "album": str(album) if album else "",
        "year": str(year),
        "img_url": str(img_url) if img_url else ""
    }

    new_table.put_item(Item=new_item)
    inserted += 1

print("Inserted into music-final:", inserted)
