import PyPDF2
import json
import re

# List of locations to search for
CITIES = [
    "Paris", "Pamplona", "Bayonne", "Burguete", "San Sebastian", "Madrid", 
    "Biarritz", "Hendaye", "Saint-Jean-Pied-de-Port", "Roncesvalles", 
    "Tours", "Bordeaux", "Dax"
]

ESTABLISHMENTS = [
    "Select", "Rotonde", "Dome", "Napolitain", "Montoya", "Iruña", 
    "Crillon", "Ritz", "Zelli's", "Dingo", "Closerie des Lilas", "Montana"
]

# Manual overrides for establishments that no longer exist or need specific queries
ESTABLISHMENT_OVERRIDES = {
    "Napolitain": "1 Boulevard des Capucines, Paris, France",
    "Select": "Le Select (Paris)",
    "Zelli's": "Zelli's Paris", # Closed, but historically in Montmartre
    "Dingo": "Dingo Bar Paris", # Now Auberge de Venise
    "Closerie des Lilas": "La Closerie des Lilas Paris",
    "Rotonde": "La Rotonde Montparnasse",
    "Dome": "Le Dôme Café Paris",
    "Iruña": "Café Iruña Pamplona",
    "Montoya": "Hotel Montoya Pamplona", # Fictional name for Hotel Quintana
    "Crillon": "Hôtel de Crillon Paris",
    "Ritz": "Ritz Paris",
    "Montana": "Hostal Aguilar, Madrid"
}

# Establishment Descriptions (In The Book)
ESTABLISHMENT_DESCRIPTIONS = {
    "Select": "The Café Select in Montparnasse is the first bar mentioned in the novel. It is where Jake Barnes meets Robert Cohn and where they frequently gather to drink and watch the passing crowd.",
    "Rotonde": "Across the street from the Select, the Rotonde is another popular Montparnasse café. Jake regards it with some disdain, noting that 'no matter what café in Montparnasse you ask a taxi-driver to bring you to... they always take you to the Rotonde.'",
    "Dome": "The Dôme is a major hub for the expatriate community. Jake meets Brett Ashley here, and it serves as a central meeting point for the characters in Paris.",
    "Napolitain": "A more upscale café on the Right Bank where Jake and Robert Cohn have a drink. It represents a shift from the bohemian Left Bank atmosphere to a wealthier setting.",
    "Zelli's": "A jazz club in Montmartre where Jake and Brett go dancing. It captures the frantic, late-night energy of 1920s Paris nightlife.",
    "Dingo": "The Dingo Bar is where Jake first meets Mike Campbell. It is described as a place for serious drinkers and is significant for introducing Mike's chaotic energy to the group.",
    "Closerie des Lilas": "Jake's favorite café, described as one of the best cafes in Paris. It is where he comes to write and finds a sense of peace away from the rowdier crowds of the Select or Dôme.",
    "Crillon": "The Hôtel de Crillon is where Jake waits for Brett, highlighting the disparity between his deep love for her and her elusive nature. It is a symbol of high-society Paris.",
    "Ritz": "The Ritz is the setting for the novel's famous final scene. Jake and Brett have a final meal and taxi ride here, underscoring the tragedy of their relationship amidst luxury.",
    "Iruña": "The Café Iruña in Pamplona is the group's headquarters during the fiesta. It is where they spend hours drinking and watching the crowds in the square, and where many key confrontations occur.",
    "Montoya": "Based on the real Hotel Quintana, the Hotel Montoya is where the group stays in Pamplona. Montoya, the owner, is an aficionado who initially respects Jake but grows disappointed as Jake associates with the 'corrupt' expatriates.",
    "Montana": "The Hotel Montana (Hostal Aguilar) in Madrid is where Brett stays after leaving Romero. It is the setting for the novel's denouement, where Jake comes to rescue Brett one last time."
}

# City Metadata (Descriptions and Roles)
# Updated with Wikimedia Commons direct image links
CITY_METADATA = {
    "Paris": {
        "real_desc": "The capital of France, known for its art, fashion, gastronomy, and culture. In the 1920s, it was a hub for the 'Lost Generation' of expatriate writers and artists.",
        "book_role": "The starting point of the novel where the characters live a dissolute life of cafes, drinking, and dancing before their journey to Spain.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/La_Tour_Eiffel_vue_de_la_Tour_Saint-Jacques_-_Paris_August_2014_%2814869151433%29.jpg/800px-La_Tour_Eiffel_vue_de_la_Tour_Saint-Jacques_-_Paris_August_2014_%2814869151433%29.jpg"
    },
    "Pamplona": {
        "real_desc": "The capital of Navarre province in northern Spain, famous for the running of the bulls during the San Fermín festival.",
        "book_role": "The central setting for the fiesta (San Fermín), where the group's tensions boil over amidst the bullfighting and drinking.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Pamplona_-_Ayuntamiento_1.jpg/800px-Pamplona_-_Ayuntamiento_1.jpg"
    },
    "Bayonne": {
        "real_desc": "A city in the French Basque Country, known for its chocolate, ham, and proximity to the Spanish border.",
        "book_role": "A quiet stopover where Jake and Bill relax and fish before the chaos of Pamplona.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e4/Bayonne_Nive_quais_1.jpg/800px-Bayonne_Nive_quais_1.jpg"
    },
    "Burguete": {
        "real_desc": "A small village in the Pyrenees mountains of Navarre, Spain, popular for trout fishing.",
        "book_role": "An idyllic, peaceful retreat where Jake and Bill go fishing to escape the city life.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Auritz-Burguete.jpg/800px-Auritz-Burguete.jpg"
    },
    "San Sebastian": {
        "real_desc": "A resort town on the Bay of Biscay in Spain's mountainous Basque Country, known for its beaches and world-class restaurants.",
        "book_role": "A place of relaxation for Jake after the fiesta, where he swims and tries to recover.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f3/San_Sebastian_Donostia.jpg/800px-San_Sebastian_Donostia.jpg"
    },
    "Madrid": {
        "real_desc": "The capital of Spain, a city of elegant boulevards and expansive, manicured parks.",
        "book_role": "The final destination where the story concludes, representing the end of the journey and the relationship between Jake and Brett.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/44/Plaza_Mayor_de_Madrid_02.jpg/800px-Plaza_Mayor_de_Madrid_02.jpg"
    },
    "Biarritz": {
        "real_desc": "An elegant seaside town on southwestern France's Basque coast, a popular resort for European royalty.",
        "book_role": "Mentioned as a fashionable resort location.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a8/Biarritz_Grande_Plage.jpg/800px-Biarritz_Grande_Plage.jpg"
    },
    "Hendaye": {
        "real_desc": "A beach town in the French Basque Country, right on the border with Spain.",
        "book_role": "A border town passed through on the way to Spain.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5f/Hendaye_Plage.jpg/800px-Hendaye_Plage.jpg"
    },
    "Saint-Jean-Pied-de-Port": {
        "real_desc": "A picturesque walled town in the French Pyrenees, a traditional starting point for the Camino de Santiago.",
        "book_role": "A stop on the bus ride into the mountains.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8e/Saint-Jean-Pied-de-Port_Nive.jpg/800px-Saint-Jean-Pied-de-Port_Nive.jpg"
    },
    "Roncesvalles": {
        "real_desc": "A small village in Navarre, Spain, famous for the Battle of Roncevaux Pass and its monastery.",
        "book_role": "Where Jake and Bill get off the bus to go fishing.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c9/Roncesvalles.jpg/800px-Roncesvalles.jpg"
    },
    "Tours": {
        "real_desc": "A university town between France's Cher and Loire rivers, a gateway to the Loire Valley chateaux.",
        "book_role": "Briefly mentioned during travels.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6e/Tours_Place_Plumereau_01.jpg/800px-Tours_Place_Plumereau_01.jpg"
    },
    "Bordeaux": {
        "real_desc": "A hub of the famed wine-growing region, known for its Gothic Cathédrale Saint-André.",
        "book_role": "A transit point in their travels through France.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d6/Place_de_la_Bourse%2C_Bordeaux%2C_France.jpg/800px-Place_de_la_Bourse%2C_Bordeaux%2C_France.jpg"
    },
    "Dax": {
        "real_desc": "A commune in Nouvelle-Aquitaine, southwestern France, known for its thermal spas.",
        "book_role": "Passed through on the train to Spain.",
        "image": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/76/Dax_Adour.jpg/800px-Dax_Adour.jpg"
    }
}

def extract_chapters(pdf_path):
    chapters = []
    current_chapter_num = 0
    
    try:
        reader = PyPDF2.PdfReader(pdf_path)
        full_text = ""
        for page in reader.pages:
            full_text += page.extract_text() + "\n"
        
        parts = re.split(r'(CHAPTER\s+[IVX0-9]+)', full_text, flags=re.IGNORECASE)
        
        if len(parts) > 1:
            for i in range(1, len(parts), 2):
                chapter_header = parts[i].strip()
                chapter_content = parts[i+1].strip()
                match = re.search(r'([IVX0-9]+)', chapter_header)
                if match:
                    current_chapter_num += 1
                    chapters.append({
                        "number": current_chapter_num,
                        "text": chapter_content
                    })
        else:
            print("Could not split chapters. Check PDF format.")
            
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return []

    return chapters

def process_city_data(chapters):
    # Try to load existing data.json to preserve images, names, and manually edited descriptions
    existing_data = {}
    try:
        with open("data.json", 'r', encoding='utf-8') as f:
            old_data = json.load(f)
            for city in old_data.get("cities", []):
                # Store the entire city object to preserve manual edits to name, image, etc.
                existing_data[city["name"]] = city
                
                # Also store by original key if name was changed slightly, 
                # though mapping back is tricky without a unique ID.
                # We'll rely on the city name from CITIES list matching roughly.
        print("Loaded existing data to preserve.")
    except (FileNotFoundError, json.JSONDecodeError):
        print("No existing data.json found or invalid, using default images.")

    # Initialize data structure
    city_data = {}
    
    # Load existing images once to preserve them
    existing_images = {}
    try:
        with open("data.json", 'r', encoding='utf-8') as f:
            old_data = json.load(f)
            for city in old_data.get("cities", []):
                if "image" in city and city["image"] and "placehold.co" not in city["image"]:
                    existing_images[city["name"]] = city["image"]
    except:
        pass

    for city_name in CITIES:
        # Check if we have existing data for this city
        current_city_data = None
        
        # Simple lookup first
        if city_name in existing_data:
            current_city_data = existing_data[city_name]
        
        # If not found, maybe create new from metadata
        if not current_city_data:
             current_city_data = {
                "name": city_name,
                "real_desc": CITY_METADATA.get(city_name, {}).get("real_desc", ""),
                "book_role": CITY_METADATA.get(city_name, {}).get("book_role", ""),
                "image": CITY_METADATA.get(city_name, {}).get("image", "https://placehold.co/400?text=" + city_name),
                "chapters": [],
                "establishments": []
            }
        
        # Use existing image if available, otherwise fallback to metadata, then placeholder
        city_image = existing_images.get(city_name, CITY_METADATA.get(city_name, {}).get("image", "https://placehold.co/400?text=" + city_name))
        
        # Create a fresh object for processing, but copy over preserved fields
        city_data[city_name] = {
            "name": current_city_data.get("name", city_name), # Preserve name change
            "real_desc": current_city_data.get("real_desc", CITY_METADATA.get(city_name, {}).get("real_desc", "")),
            "book_role": current_city_data.get("book_role", CITY_METADATA.get(city_name, {}).get("book_role", "")),
            "image": city_image,
            "chapters": set(), # Will be re-populated
            "establishments": [] # Will be re-populated
        }
        
        # Also preserve establishment images if they exist in the old data
        city_data[city_name]["_preserved_est_images"] = {}
        if current_city_data and "establishments" in current_city_data:
            for est in current_city_data["establishments"]:
                if "image" in est and "placehold.co" not in est["image"]:
                    city_data[city_name]["_preserved_est_images"][est["name"]] = est["image"]

    
    # Helper to track establishments we've already added to a city to avoid dupes
    added_establishments = {city: set() for city in CITIES}

    for chapter in chapters:
        text = chapter['text']
        chapter_num = chapter['number']
        
        # 1. Find Cities in this chapter
        # We need to know indices of cities in this chapter for proximity check
        city_indices = {} 
        
        for city in CITIES:
            matches = list(re.finditer(r'\b' + re.escape(city) + r'\b', text))
            if matches:
                # Add chapter to city's list
                city_data[city]["chapters"].add(chapter_num)
                # Store indices
                city_indices[city] = [m.start() for m in matches]

        # 2. Find Establishments in this chapter and assign to closest city
        for est in ESTABLISHMENTS:
            matches = list(re.finditer(r'\b' + re.escape(est) + r'\b', text))
            if matches:
                # Decide which city this establishment belongs to
                target_city = None
                
                # Check overrides first (some establishments belong to specific cities regardless of text proximity)
                if est in ESTABLISHMENT_OVERRIDES:
                    # Infer city from override string or knowledge
                    # Simple heuristic: check if city name is in override address
                    for city in CITIES:
                        # "Paris" in "Le Select (Paris)"
                        if city in ESTABLISHMENT_OVERRIDES[est]:
                            target_city = city
                            break
                    # If override doesn't mention city explicitly, fallback to proximity or default
                    if not target_city and "Madrid" in ESTABLISHMENT_OVERRIDES[est]: target_city = "Madrid"
                
                # If no override or override didn't give city, use proximity
                if not target_city:
                    closest_city = None
                    min_dist = float('inf')
                    for match in matches:
                        est_idx = match.start()
                        for city, indices in city_indices.items():
                            for city_idx in indices:
                                dist = abs(est_idx - city_idx)
                                if dist < min_dist:
                                    min_dist = dist
                                    closest_city = city
                    target_city = closest_city
                
                # If we found a city for this establishment
                if target_city and est not in added_establishments[target_city]:
                    
                    # Prepare map query
                    if est in ESTABLISHMENT_OVERRIDES:
                        query = ESTABLISHMENT_OVERRIDES[est]
                    else:
                        city_query = target_city
                        if target_city == "Bayonne": city_query = "Bayonne France"
                        query = f"{est} {city_query}"
                    
                    # Prepare description
                    desc = ESTABLISHMENT_DESCRIPTIONS.get(est, f"A location mentioned in the novel.")
                    
                    # Check if we have a preserved image for this establishment
                    est_image = f"https://placehold.co/400?text={est}"
                    if est in city_data[target_city]["_preserved_est_images"]:
                        est_image = city_data[target_city]["_preserved_est_images"][est]

                    city_data[target_city]["establishments"].append({
                        "name": est,
                        "mapLink": f"https://www.google.com/maps/search/?api=1&query={query}",
                        "image": est_image,
                        "description": desc
                    })
                    added_establishments[target_city].add(est)

    # Convert sets to lists and format for JSON
    final_output = {"cities": []}
    for city_name in CITIES:
        data = city_data[city_name]
        # Clean up temporary field
        if "_preserved_est_images" in data:
            del data["_preserved_est_images"]
            
        # Only include cities that actually appear in the book
        if data["chapters"]:
            data["chapters"] = sorted(list(data["chapters"]))
            final_output["cities"].append(data)
            
    return final_output

def main():
    pdf_path = "The Sun Also Rises by Ernest Hemingway.pdf"
    output_path = "data.json"
    
    print(f"Extracting text from {pdf_path}...")
    chapters = extract_chapters(pdf_path)
    
    print("Processing city data...")
    final_data = process_city_data(chapters)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, indent=4)
        
    print(f"Data saved to {output_path}")

if __name__ == "__main__":
    main()
