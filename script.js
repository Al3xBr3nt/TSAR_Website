// Function to fetch and display data
async function loadData() {
    console.log("Starting to load data...");
    
    const citiesList = document.getElementById('cities-list');
    if (!citiesList) {
        console.error("Cities list container not found!");
        return;
    }

    try {
        const response = await fetch('data.json');
        
        if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
        }
        
        const data = await response.json();
        console.log("Data loaded:", data);
        
        // Sort cities by their first mentioned chapter
        data.cities.sort((a, b) => {
            // Get the first chapter number for each city
            // Assuming chapters are sorted arrays of numbers
            const firstChapterA = a.chapters && a.chapters.length > 0 ? a.chapters[0] : Infinity;
            const firstChapterB = b.chapters && b.chapters.length > 0 ? b.chapters[0] : Infinity;
            return firstChapterA - firstChapterB;
        });

        // Loop through cities
        data.cities.forEach(city => {
            const cityBlock = createCityBlock(city);
            citiesList.appendChild(cityBlock);
        });

    } catch (error) {
        console.error("Error fetching data:", error);
        if (citiesList) {
            citiesList.innerHTML = `<div style="color: red; padding: 20px; text-align: center;">
                <h3>Error Loading Data</h3>
                <p>Could not load data.json. Ensure you are running a local server.</p>
                <p><code>python -m http.server</code></p>
            </div>`;
        }
    }
}

function createCityBlock(city) {
    const block = document.createElement('div');
    block.className = 'city-block';
    
    // Format chapter list
    const chaptersStr = city.chapters.join(', ');
    
    // Create Header Section (Visible by default)
    const header = document.createElement('div');
    header.className = 'city-header';
    
    // Determine map query (handle Bayonne specially if needed, though simple name usually works)
    let mapQuery = city.name;
    if (city.name === "Bayonne") mapQuery = "Bayonne France";
    else if (city.name === "Pamplona") mapQuery = "Pamplona Spain";
    else if (city.name === "Tours") mapQuery = "Tours France";
    
    header.innerHTML = `
        <div class="city-info">
            <div class="city-name">${city.name}</div>
            <div class="city-desc">${city.real_desc || 'A city mentioned in the novel.'}</div>
            <div class="book-role">
                <span class="role-label">In The Book:</span> ${city.book_role || 'The characters visit this location.'}
            </div>
            
            <div class="city-map-link">
                <a href="https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(mapQuery)}" target="_blank" onclick="event.stopPropagation()" style="color: #d2691e; text-decoration: none; font-weight: bold; font-size: 0.9em; display: inline-block; margin-top: 10px;">
                    <span style="margin-right: 5px;">📍</span>View ${city.name} on Google Maps
                </a>
            </div>

            <div class="chapters-list" style="margin-top: 15px;">Mentioned in Chapters: ${chaptersStr}</div>
        </div>
        <div class="city-image">
            <img src="${city.image}" alt="${city.name}">
        </div>
    `;
    
    // Create Establishments Section (Hidden by default)
    const establishmentsContainer = document.createElement('div');
    establishmentsContainer.className = 'establishments-container';

    if (city.establishments && city.establishments.length > 0) {
        // Create Grid for cards
        const establishmentsGrid = document.createElement('div');
        establishmentsGrid.className = 'establishments-grid';

        city.establishments.forEach(est => {
            const estCard = document.createElement('div');
            estCard.className = 'establishment-card';
            
            // Generate inner HTML structure
            estCard.innerHTML = `
                <img src="${est.image}" alt="${est.name}">
                <div class="establishment-content">
                    <div class="establishment-name">${est.name}</div>
                    
                    <div class="establishment-role">In The Book: ${est.description}</div>
                    
                    <div class="establishment-map-link">
                         <a href="${est.mapLink}" target="_blank" onclick="event.stopPropagation()">
                            <span style="margin-right: 5px;">📍</span> View on Google Maps
                         </a>
                    </div>
                </div>
            `;
            establishmentsGrid.appendChild(estCard);
        });
        establishmentsContainer.appendChild(establishmentsGrid);
    } else {
        const noEst = document.createElement('div');
        noEst.className = 'no-establishments';
        noEst.textContent = 'No specific establishments listed in this city.';
        establishmentsContainer.appendChild(noEst);
    }

    // Add Toggle Event
    block.onclick = (e) => {
        // Toggle the 'open' class on the establishments container
        const isOpen = establishmentsContainer.classList.contains('open');
        
        // Close all other open blocks
        document.querySelectorAll('.establishments-container.open').forEach(el => {
            el.classList.remove('open');
            el.style.maxHeight = null;
        });

        if (!isOpen) {
            establishmentsContainer.classList.add('open');
            // Calculate height for transition
            establishmentsContainer.style.maxHeight = establishmentsContainer.scrollHeight + "px";
        }
    };

    block.appendChild(header);
    block.appendChild(establishmentsContainer);
    
    return block;
}

// Load data when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', loadData);
} else {
    loadData();
}
