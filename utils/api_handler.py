import requests

def fetch_all_products_from_api():
    url = "https://dummyjson.com/products?limit=100"
    response = requests.get(url)
    response.raise_for_status()

    data = response.json()  # API response
    products = data["products"]

    output = []
    for p in products:
        output.append({
            "id": p.get("id"),
            "title": p.get("title"),
            "category": p.get("category"),
            "brand": p.get("brand"),
            "price": p.get("price"),
            "rating": p.get("rating")
        })

    return output


# Example usage
products = fetch_all_products_from_api()
for product in products[:100]:  # show first 100
    print(product)

    import requests

def fetch_products_by_title():
    url = "https://dummyjson.com/products?limit=100"
    response = requests.get(url)
    response.raise_for_status()

    data = response.json()
    products = data["products"]

    output = {}

    for p in products:
        title = p.get("title")

        output[title] = {
            "title": p.get("title"),
            "category": p.get("category"),
            "brand": p.get("brand"),
            "rating": p.get("rating")
        }

    return output


# Example usage
products_by_title = fetch_products_by_title()

# Print first 3 entries
for i, (title, details) in enumerate(products_by_title.items()):
    if i == 100:
        break
    print(f"{title}: {details}")

