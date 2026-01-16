import streamlit as st
import pandas as pd

# --- 1. CONFIGURATION ---

st.set_page_config(page_title="Salary AI: The Complete Edition", layout="wide")

STATE_TAX_MAP = {
    'AL': 'prog_med', 'AK': 'none', 'AZ': 'flat_low', 'AR': 'prog_med', 
    'CA': 'prog_high', 'CO': 'flat_med', 'CT': 'prog_med', 'DE': 'prog_med', 
    'FL': 'none', 'GA': 'prog_med', 'HI': 'prog_high', 'ID': 'prog_med', 
    'IL': 'flat_med', 'IN': 'flat_low', 'IA': 'prog_med', 'KS': 'prog_med', 
    'KY': 'flat_med', 'LA': 'prog_med', 'ME': 'prog_med', 'MD': 'prog_med', 
    'MA': 'flat_med', 'MI': 'flat_med', 'MN': 'prog_high', 'MS': 'prog_med', 
    'MO': 'prog_med', 'MT': 'prog_med', 'NE': 'prog_med', 'NV': 'none', 
    'NH': 'none', 'NJ': 'prog_high', 'NM': 'prog_med', 'NY': 'prog_high', 
    'NC': 'flat_med', 'ND': 'flat_low', 'OH': 'flat_low', 'OK': 'prog_med', 
    'OR': 'prog_high', 'PA': 'flat_low', 'RI': 'prog_med', 'SC': 'prog_med', 
    'SD': 'none', 'TN': 'none', 'TX': 'none', 'UT': 'flat_med', 
    'VT': 'prog_high', 'VA': 'prog_med', 'WA': 'none', 'WV': 'prog_med', 
    'WI': 'prog_med', 'WY': 'none', 'DC': 'prog_high'
}

LOCAL_TAX_OVERRIDES = {
    "New York, NY": 0.038, "Yonkers, NY": 0.019, "Philadelphia, PA": 0.0375, 
    "St. Louis, MO": 0.01, "Kansas City, MO": 0.01, "Cleveland, OH": 0.025, 
    "Columbus, OH": 0.025, "Cincinnati, OH": 0.018, "Detroit, MI": 0.024, 
    "Baltimore, MD": 0.032, "Portland, OR": 0.025, "Louisville, KY": 0.022, 
    "Wilmington, DE": 0.0125, "Birmingham, AL": 0.01, "San Francisco, CA": 0.015
}

# --- 2. FAST DATA LOADING (CACHED) ---

@st.cache_data
def load_data_v12():
    # Base RPP Data
    base_rpp = {
        "US National Average": 100.0,
        "Birmingham, AL": 89.7, "Huntsville, AL": 91.2, "Mobile, AL": 87.2,
        "Anchorage, AK": 103.5, "Phoenix, AZ": 98.4, "Tucson, AZ": 93.5,
        "Little Rock, AR": 89.5, "Fayetteville, AR": 91.5,
        "Los Angeles, CA": 113.3, "San Francisco, CA": 117.4, "San Diego, CA": 110.8,
        "San Jose, CA": 116.1, "Sacramento, CA": 106.5, "Riverside, CA": 108.5,
        "Fresno, CA": 97.8, "Bakersfield, CA": 98.2, "Oxnard, CA": 110.5,
        "Stockton, CA": 101.5, "Modesto, CA": 102.5, "Santa Rosa, CA": 112.5,
        "Vallejo, CA": 108.5, "Santa Cruz, CA": 118.5, "Salinas, CA": 112.5,
        "San Luis Obispo, CA": 109.5, "Santa Maria, CA": 105.5, "Napa, CA": 115.2,
        "Denver, CO": 105.6, "Colorado Springs, CO": 101.5, "Boulder, CO": 108.9,
        "Hartford, CT": 100.8, "Bridgeport, CT": 109.8, "New Haven, CT": 106.5,
        "Wilmington, DE": 102.5, "Washington, DC": 111.6,
        "Miami, FL": 104.9, "Tampa, FL": 100.5, "Orlando, FL": 100.1,
        "Jacksonville, FL": 100.5, "Sarasota, FL": 103.5, "Cape Coral, FL": 101.5,
        "Atlanta, GA": 99.4, "Augusta, GA": 89.5, "Savannah, GA": 95.5,
        "Honolulu, HI": 112.5, "Boise, ID": 98.5,
        "Chicago, IL": 104.1, "Peoria, IL": 88.5, "Indianapolis, IN": 93.5,
        "Des Moines, IA": 92.5, "Wichita, KS": 89.5,
        "Louisville, KY": 90.8, "Lexington, KY": 90.5,
        "New Orleans, LA": 93.5, "Baton Rouge, LA": 90.8,
        "Portland, ME": 101.5, "Baltimore, MD": 102.5,
        "Boston, MA": 112.5, "Worcester, MA": 102.5,
        "Detroit, MI": 93.4, "Grand Rapids, MI": 91.5, "Ann Arbor, MI": 101.2,
        "Minneapolis, MN": 101.4, "Jackson, MS": 88.5,
        "St. Louis, MO": 90.6, "Kansas City, MO": 92.5,
        "Las Vegas, NV": 97.0, "Reno, NV": 98.5,
        "Manchester, NH": 102.5, "Trenton, NJ": 105.5,
        "Albuquerque, NM": 93.4,
        "New York, NY": 125.7, "Buffalo, NY": 93.5, "Rochester, NY": 94.5, "Albany, NY": 98.7,
        "Charlotte, NC": 96.5, "Raleigh, NC": 97.5, "Durham, NC": 97.2,
        "Fargo, ND": 92.5,
        "Columbus, OH": 94.5, "Cleveland, OH": 89.4, "Cincinnati, OH": 91.8,
        "Oklahoma City, OK": 89.5, "Tulsa, OK": 88.5,
        "Portland, OR": 103.8, "Eugene, OR": 99.2,
        "Philadelphia, PA": 102.6, "Pittsburgh, PA": 91.5, "Allentown, PA": 97.5,
        "Providence, RI": 102.5,
        "Charleston, SC": 98.9, "Columbia, SC": 91.5, "Greenville, SC": 91.2,
        "Sioux Falls, SD": 92.5,
        "Nashville, TN": 97.6, "Memphis, TN": 89.5, "Knoxville, TN": 89.5,
        "Dallas, TX": 100.2, "Houston, TX": 98.6, "Austin, TX": 100.9,
        "San Antonio, TX": 96.0, "Fort Worth, TX": 100.2, "El Paso, TX": 87.5,
        "Waco, TX": 91.5, "Plano, TX": 100.2,
        "Salt Lake City, UT": 100.5, "Provo, UT": 96.5,
        "Burlington, VT": 103.1,
        "Virginia Beach, VA": 96.5, "Richmond, VA": 95.5,
        "Seattle, WA": 111.3, "Spokane, WA": 96.5,
        "Charleston, WV": 86.2,
        "Milwaukee, WI": 95.2, "Madison, WI": 97.5,
        "Cheyenne, WY": 93.1
    }

    # MERGED SUBURB LIST (V10 General + V11 California)
    suburb_map = {
        # --- CALIFORNIA: BAY AREA ---
        "Oakland, CA": "San Francisco, CA", "Berkeley, CA": "San Francisco, CA", "Fremont, CA": "San Francisco, CA",
        "Hayward, CA": "San Francisco, CA", "Concord, CA": "San Francisco, CA", "Walnut Creek, CA": "San Francisco, CA",
        "San Mateo, CA": "San Francisco, CA", "Redwood City, CA": "San Francisco, CA", "San Rafael, CA": "San Francisco, CA",
        "Daly City, CA": "San Francisco, CA", "South San Francisco, CA": "San Francisco, CA", "San Bruno, CA": "San Francisco, CA",
        "Pacifica, CA": "San Francisco, CA", "Menlo Park, CA": "San Francisco, CA", "Burlingame, CA": "San Francisco, CA",
        "San Carlos, CA": "San Francisco, CA", "Foster City, CA": "San Francisco, CA", "Alameda, CA": "San Francisco, CA",
        "San Leandro, CA": "San Francisco, CA", "Livermore, CA": "San Francisco, CA", "Pleasanton, CA": "San Francisco, CA",
        "Dublin, CA": "San Francisco, CA", "Brentwood, CA": "San Francisco, CA", "Antioch, CA": "San Francisco, CA",
        "Pittsburg, CA": "San Francisco, CA", "Richmond, CA": "San Francisco, CA", "Novato, CA": "San Francisco, CA",
        "Mill Valley, CA": "San Francisco, CA",
        # CA - South Bay / Silicon Valley
        "Palo Alto, CA": "San Jose, CA", "Mountain View, CA": "San Jose, CA", "Sunnyvale, CA": "San Jose, CA",
        "Santa Clara, CA": "San Jose, CA", "Cupertino, CA": "San Jose, CA", "Milpitas, CA": "San Jose, CA",
        "Gilroy, CA": "San Jose, CA", "Morgan Hill, CA": "San Jose, CA", "Los Gatos, CA": "San Jose, CA",
        "Saratoga, CA": "San Jose, CA", "Campbell, CA": "San Jose, CA",
        # CA - Los Angeles County
        "Long Beach, CA": "Los Angeles, CA", "Anaheim, CA": "Los Angeles, CA", "Santa Ana, CA": "Los Angeles, CA",
        "Irvine, CA": "Los Angeles, CA", "Glendale, CA": "Los Angeles, CA", "Huntington Beach, CA": "Los Angeles, CA",
        "Santa Clarita, CA": "Los Angeles, CA", "Lancaster, CA": "Los Angeles, CA", "Palmdale, CA": "Los Angeles, CA",
        "Pomona, CA": "Los Angeles, CA", "Torrance, CA": "Los Angeles, CA", "Pasadena, CA": "Los Angeles, CA",
        "El Monte, CA": "Los Angeles, CA", "Downey, CA": "Los Angeles, CA", "Inglewood, CA": "Los Angeles, CA",
        "West Covina, CA": "Los Angeles, CA", "Norwalk, CA": "Los Angeles, CA", "Burbank, CA": "Los Angeles, CA",
        "Compton, CA": "Los Angeles, CA", "South Gate, CA": "Los Angeles, CA", "Carson, CA": "Los Angeles, CA",
        "Santa Monica, CA": "Los Angeles, CA", "Whittier, CA": "Los Angeles, CA", "Hawthorne, CA": "Los Angeles, CA",
        "Alhambra, CA": "Los Angeles, CA", "Lakewood, CA": "Los Angeles, CA", "Bellflower, CA": "Los Angeles, CA",
        "Baldwin Park, CA": "Los Angeles, CA", "Lynwood, CA": "Los Angeles, CA", "Redondo Beach, CA": "Los Angeles, CA",
        "Pico Rivera, CA": "Los Angeles, CA", "Montebello, CA": "Los Angeles, CA", "Monterey Park, CA": "Los Angeles, CA",
        "Gardena, CA": "Los Angeles, CA", "Huntington Park, CA": "Los Angeles, CA", "Arcadia, CA": "Los Angeles, CA",
        "Diamond Bar, CA": "Los Angeles, CA", "Paramount, CA": "Los Angeles, CA", "Rosemead, CA": "Los Angeles, CA",
        "Glendora, CA": "Los Angeles, CA", "Cerritos, CA": "Los Angeles, CA", "La Mirada, CA": "Los Angeles, CA",
        "Covina, CA": "Los Angeles, CA", "Azusa, CA": "Los Angeles, CA", "Bell Gardens, CA": "Los Angeles, CA",
        "La Puente, CA": "Los Angeles, CA", "Rancho Palos Verdes, CA": "Los Angeles, CA", "Culver City, CA": "Los Angeles, CA",
        "Beverly Hills, CA": "Los Angeles, CA", "West Hollywood, CA": "Los Angeles, CA", "Manhattan Beach, CA": "Los Angeles, CA",
        # CA - Orange County (Mapped to LA MSA)
        "Orange, CA": "Los Angeles, CA", "Fullerton, CA": "Los Angeles, CA", "Costa Mesa, CA": "Los Angeles, CA",
        "Mission Viejo, CA": "Los Angeles, CA", "Westminster, CA": "Los Angeles, CA", "Newport Beach, CA": "Los Angeles, CA",
        "Buena Park, CA": "Los Angeles, CA", "Lake Forest, CA": "Los Angeles, CA", "Tustin, CA": "Los Angeles, CA",
        "Yorba Linda, CA": "Los Angeles, CA", "San Clemente, CA": "Los Angeles, CA", "Laguna Niguel, CA": "Los Angeles, CA",
        "La Habra, CA": "Los Angeles, CA", "Fountain Valley, CA": "Los Angeles, CA", "Placentia, CA": "Los Angeles, CA",
        "Aliso Viejo, CA": "Los Angeles, CA", "Cypress, CA": "Los Angeles, CA", "Brea, CA": "Los Angeles, CA",
        # CA - Inland Empire (Riverside/San Bernardino)
        "Moreno Valley, CA": "Riverside, CA", "San Bernardino, CA": "Riverside, CA", "Fontana, CA": "Riverside, CA",
        "Ontario, CA": "Riverside, CA", "Corona, CA": "Riverside, CA", "Rancho Cucamonga, CA": "Riverside, CA",
        "Victorville, CA": "Riverside, CA", "Temecula, CA": "Riverside, CA", "Murrieta, CA": "Riverside, CA",
        "Rialto, CA": "Riverside, CA", "Hesperia, CA": "Riverside, CA", "Chino, CA": "Riverside, CA",
        "Chino Hills, CA": "Riverside, CA", "Indio, CA": "Riverside, CA", "Upland, CA": "Riverside, CA",
        "Hemet, CA": "Riverside, CA", "Redlands, CA": "Riverside, CA", "Apple Valley, CA": "Riverside, CA",
        "Jurupa Valley, CA": "Riverside, CA", "Menifee, CA": "Riverside, CA", "Lake Elsinore, CA": "Riverside, CA",
        "Eastvale, CA": "Riverside, CA", "Cathedral City, CA": "Riverside, CA", "Palm Desert, CA": "Riverside, CA",
        "Palm Springs, CA": "Riverside, CA", "Highland, CA": "Riverside, CA", "Colton, CA": "Riverside, CA",
        # CA - San Diego
        "Chula Vista, CA": "San Diego, CA", "Oceanside, CA": "San Diego, CA", "Escondido, CA": "San Diego, CA",
        "Carlsbad, CA": "San Diego, CA", "El Cajon, CA": "San Diego, CA", "Vista, CA": "San Diego, CA",
        "San Marcos, CA": "San Diego, CA", "Encinitas, CA": "San Diego, CA", "National City, CA": "San Diego, CA",
        "La Mesa, CA": "San Diego, CA", "Santee, CA": "San Diego, CA", "Poway, CA": "San Diego, CA",
        "Imperial Beach, CA": "San Diego, CA", "Lemon Grove, CA": "San Diego, CA", "Coronado, CA": "San Diego, CA",
        # CA - Sacramento
        "Elk Grove, CA": "Sacramento, CA", "Roseville, CA": "Sacramento, CA", "Citrus Heights, CA": "Sacramento, CA",
        "Davis, CA": "Sacramento, CA", "Folsom, CA": "Sacramento, CA", "Rancho Cordova, CA": "Sacramento, CA",
        "Rocklin, CA": "Sacramento, CA", "Woodland, CA": "Sacramento, CA", "West Sacramento, CA": "Sacramento, CA",
        "Lincoln, CA": "Sacramento, CA",
        # CA - Ventura (Mapped to Oxnard MSA)
        "Thousand Oaks, CA": "Oxnard, CA", "Simi Valley, CA": "Oxnard, CA", "Ventura, CA": "Oxnard, CA",
        "Camarillo, CA": "Oxnard, CA", "Moorpark, CA": "Oxnard, CA",

        # --- TEXAS (DFW/Houston/Austin) ---
        "Plano, TX": "Dallas, TX", "Irving, TX": "Dallas, TX", "Garland, TX": "Dallas, TX",
        "Frisco, TX": "Dallas, TX", "McKinney, TX": "Dallas, TX", "Grand Prairie, TX": "Dallas, TX",
        "Denton, TX": "Dallas, TX", "Richardson, TX": "Dallas, TX", "Arlington, TX": "Fort Worth, TX",
        "Lewisville, TX": "Dallas, TX", "Mesquite, TX": "Dallas, TX", "Allen, TX": "Dallas, TX",
        "Flower Mound, TX": "Dallas, TX", "Rockwall, TX": "Dallas, TX", "Grapevine, TX": "Dallas, TX",
        "Pasadena, TX": "Houston, TX", "Pearland, TX": "Houston, TX", "Sugar Land, TX": "Houston, TX",
        "The Woodlands, TX": "Houston, TX", "League City, TX": "Houston, TX", "Baytown, TX": "Houston, TX",
        "Missouri City, TX": "Houston, TX", "Conroe, TX": "Houston, TX", "Galveston, TX": "Houston, TX",
        "Katy, TX": "Houston, TX", "Spring, TX": "Houston, TX", "Friendswood, TX": "Houston, TX",
        "Round Rock, TX": "Austin, TX", "Cedar Park, TX": "Austin, TX", "Georgetown, TX": "Austin, TX",
        "Pflugerville, TX": "Austin, TX", "San Marcos, TX": "Austin, TX", "New Braunfels, TX": "San Antonio, TX",
        "Schertz, TX": "San Antonio, TX", "Seguin, TX": "San Antonio, TX",

        # --- FLORIDA ---
        "Fort Lauderdale, FL": "Miami, FL", "Pembroke Pines, FL": "Miami, FL", "Hollywood, FL": "Miami, FL",
        "Miramar, FL": "Miami, FL", "Coral Springs, FL": "Miami, FL", "Hialeah, FL": "Miami, FL",
        "West Palm Beach, FL": "Miami, FL", "Boca Raton, FL": "Miami, FL", "Pompano Beach, FL": "Miami, FL",
        "Davie, FL": "Miami, FL", "Miami Beach, FL": "Miami, FL", "Plantation, FL": "Miami, FL",
        "Sunrise, FL": "Miami, FL", "Deerfield Beach, FL": "Miami, FL", "Boynton Beach, FL": "Miami, FL",
        "Delray Beach, FL": "Miami, FL", "Homestead, FL": "Miami, FL", "Jupiter, FL": "Miami, FL",
        "St. Petersburg, FL": "Tampa, FL", "Clearwater, FL": "Tampa, FL", "Largo, FL": "Tampa, FL",
        "Bradenton, FL": "Sarasota, FL", "Venice, FL": "Sarasota, FL", "Kissimmee, FL": "Orlando, FL",
        "Sanford, FL": "Orlando, FL", "St. Augustine, FL": "Jacksonville, FL", "Orange Park, FL": "Jacksonville, FL",
        "Fernandina Beach, FL": "Jacksonville, FL",

        # --- NEW YORK / NJ ---
        "Brooklyn, NY": "New York, NY", "Queens, NY": "New York, NY", "Manhattan, NY": "New York, NY",
        "Bronx, NY": "New York, NY", "Staten Island, NY": "New York, NY", "Yonkers, NY": "New York, NY",
        "New Rochelle, NY": "New York, NY", "Mount Vernon, NY": "New York, NY", "White Plains, NY": "New York, NY",
        "Hempstead, NY": "New York, NY", "Brookhaven, NY": "New York, NY", "Islip, NY": "New York, NY",
        "Oyster Bay, NY": "New York, NY", "Newark, NJ": "New York, NY", "Jersey City, NJ": "New York, NY",
        "Paterson, NJ": "New York, NY", "Elizabeth, NJ": "New York, NY", "Edison, NJ": "New York, NY",
        "Woodbridge, NJ": "New York, NY", "Lakewood, NJ": "New York, NY", "Toms River, NJ": "New York, NY",
        "Clifton, NJ": "New York, NY", "Hoboken, NJ": "New York, NY", "Princeton, NJ": "Trenton, NJ",

        # --- ILLINOIS ---
        "Aurora, IL": "Chicago, IL", "Naperville, IL": "Chicago, IL", "Joliet, IL": "Chicago, IL",
        "Elgin, IL": "Chicago, IL", "Waukegan, IL": "Chicago, IL", "Cicero, IL": "Chicago, IL",
        "Arlington Heights, IL": "Chicago, IL", "Evanston, IL": "Chicago, IL", "Schaumburg, IL": "Chicago, IL",
        "Bolingbrook, IL": "Chicago, IL", "Palatine, IL": "Chicago, IL", "Skokie, IL": "Chicago, IL",
        "Des Plaines, IL": "Chicago, IL", "Orland Park, IL": "Chicago, IL", "Tinley Park, IL": "Chicago, IL",
        "Oak Lawn, IL": "Chicago, IL", "Berwyn, IL": "Chicago, IL", "Mount Prospect, IL": "Chicago, IL",

        # --- PENNSYLVANIA ---
        "Penn Hills, PA": "Pittsburgh, PA", "Mount Lebanon, PA": "Pittsburgh, PA", "Bethel Park, PA": "Pittsburgh, PA", 
        "Upper Darby, PA": "Philadelphia, PA", "Lower Merion, PA": "Philadelphia, PA", "Abington, PA": "Philadelphia, PA", 
        "Bensalem, PA": "Philadelphia, PA", "Haverford, PA": "Philadelphia, PA", "King of Prussia, PA": "Philadelphia, PA", 
        "Norristown, PA": "Philadelphia, PA", "Chester, PA": "Philadelphia, PA",

        # --- OHIO ---
        "Parma, OH": "Cleveland, OH", "Lorain, OH": "Cleveland, OH", "Lakewood, OH": "Cleveland, OH",
        "Elyria, OH": "Cleveland, OH", "Euclid, OH": "Cleveland, OH", "Mentor, OH": "Cleveland, OH",
        "Hamilton, OH": "Cincinnati, OH", "Middletown, OH": "Cincinnati, OH", "Fairfield, OH": "Cincinnati, OH",
        "Kettering, OH": "Dayton, OH", "Beavercreek, OH": "Dayton, OH", "Dublin, OH": "Columbus, OH",
        "Westerville, OH": "Columbus, OH", "Grove City, OH": "Columbus, OH", "Reynoldsburg, OH": "Columbus, OH",

        # --- MICHIGAN ---
        "Warren, MI": "Detroit, MI", "Sterling Heights, MI": "Detroit, MI", "Dearborn, MI": "Detroit, MI",
        "Livonia, MI": "Detroit, MI", "Troy, MI": "Detroit, MI", "Westland, MI": "Detroit, MI",
        "Farmington Hills, MI": "Detroit, MI", "Southfield, MI": "Detroit, MI", "Rochester Hills, MI": "Detroit, MI",
        "Pontiac, MI": "Detroit, MI", "Royal Oak, MI": "Detroit, MI", "Novi, MI": "Detroit, MI",

        # --- ARIZONA ---
        "Mesa, AZ": "Phoenix, AZ", "Chandler, AZ": "Phoenix, AZ", "Gilbert, AZ": "Phoenix, AZ",
        "Glendale, AZ": "Phoenix, AZ", "Scottsdale, AZ": "Phoenix, AZ", "Peoria, AZ": "Phoenix, AZ",
        "Tempe, AZ": "Phoenix, AZ", "Surprise, AZ": "Phoenix, AZ", "Goodyear, AZ": "Phoenix, AZ",
        "Buckeye, AZ": "Phoenix, AZ", "Avondale, AZ": "Phoenix, AZ",

        # --- WASHINGTON ---
        "Tacoma, WA": "Seattle, WA", "Vancouver, WA": "Portland, OR", "Bellevue, WA": "Seattle, WA",
        "Everett, WA": "Seattle, WA", "Kent, WA": "Seattle, WA", "Renton, WA": "Seattle, WA",
        "Federal Way, WA": "Seattle, WA", "Kirkland, WA": "Seattle, WA", "Auburn, WA": "Seattle, WA",
        "Redmond, WA": "Seattle, WA", "Pasco, WA": "Kennewick, WA", "Richland, WA": "Kennewick, WA",

        # --- MINNESOTA ---
        "St. Paul, MN": "Minneapolis, MN", "Bloomington, MN": "Minneapolis, MN", "Brooklyn Park, MN": "Minneapolis, MN",
        "Plymouth, MN": "Minneapolis, MN", "Woodbury, MN": "Minneapolis, MN", "Maple Grove, MN": "Minneapolis, MN",
        "Lakeville, MN": "Minneapolis, MN", "Blaine, MN": "Minneapolis, MN", "Eagan, MN": "Minneapolis, MN",
        "Eden Prairie, MN": "Minneapolis, MN", "Burnsville, MN": "Minneapolis, MN",

        # --- NORTH CAROLINA ---
        "Cary, NC": "Raleigh, NC", "High Point, NC": "Greensboro, NC", "Concord, NC": "Charlotte, NC",
        "Gastonia, NC": "Charlotte, NC", "Chapel Hill, NC": "Durham, NC", "Huntersville, NC": "Charlotte, NC",
        "Apex, NC": "Raleigh, NC", "Kannapolis, NC": "Charlotte, NC", "Wake Forest, NC": "Raleigh, NC",

        # --- TENNESSEE ---
        "Murfreesboro, TN": "Nashville, TN", "Franklin, TN": "Nashville, TN", "Hendersonville, TN": "Nashville, TN",
        "Bartlett, TN": "Memphis, TN", "Collierville, TN": "Memphis, TN", "Smyrna, TN": "Nashville, TN",

        # --- VIRGINIA / MARYLAND / DC ---
        "Norfolk, VA": "Virginia Beach, VA", "Chesapeake, VA": "Virginia Beach, VA", "Arlington, VA": "Washington, DC",
        "Newport News, VA": "Virginia Beach, VA", "Alexandria, VA": "Washington, DC", "Hampton, VA": "Virginia Beach, VA",
        "Portsmouth, VA": "Virginia Beach, VA", "Suffolk, VA": "Virginia Beach, VA", "Fairfax, VA": "Washington, DC",
        "Columbia, MD": "Baltimore, MD", "Germantown, MD": "Washington, DC", "Silver Spring, MD": "Washington, DC",
        "Waldorf, MD": "Washington, DC", "Ellicott City, MD": "Baltimore, MD", "Frederick, MD": "Washington, DC",
        "Rockville, MD": "Washington, DC", "Gaithersburg, MD": "Washington, DC", "Bethesda, MD": "Washington, DC",
        "Towson, MD": "Baltimore, MD", "Bowie, MD": "Washington, DC",

        # --- COLORADO ---
        "Aurora, CO": "Denver, CO", "Lakewood, CO": "Denver, CO", "Thornton, CO": "Denver, CO",
        "Arvada, CO": "Denver, CO", "Westminster, CO": "Denver, CO", "Centennial, CO": "Denver, CO",
        "Highlands Ranch, CO": "Denver, CO", "Longmont, CO": "Boulder, CO", "Loveland, CO": "Fort Collins, CO",
        "Broomfield, CO": "Denver, CO", "Castle Rock, CO": "Denver, CO", "Parker, CO": "Denver, CO",

        # --- NEVADA ---
        "Henderson, NV": "Las Vegas, NV", "North Las Vegas, NV": "Las Vegas, NV", "Sparks, NV": "Reno, NV",

        # --- MISSOURI ---
        "Independence, MO": "Kansas City, MO", "Lee's Summit, MO": "Kansas City, MO", "O'Fallon, MO": "St. Louis, MO",
        "St. Charles, MO": "St. Louis, MO", "Blue Springs, MO": "Kansas City, MO", "Florissant, MO": "St. Louis, MO",

        # --- OREGON ---
        "Gresham, OR": "Portland, OR", "Hillsboro, OR": "Portland, OR", "Beaverton, OR": "Portland, OR",
        "Tigard, OR": "Portland, OR", "Lake Oswego, OR": "Portland, OR", "Keizer, OR": "Salem, OR",
        "Springfield, OR": "Eugene, OR",

        # --- WISCONSIN ---
        "Kenosha, WI": "Chicago, IL", "Racine, WI": "Milwaukee, WI", "Waukesha, WI": "Milwaukee, WI",
        "West Allis, WI": "Milwaukee, WI", "Wauwatosa, WI": "Milwaukee, WI",

        # --- UTAH ---
        "West Valley City, UT": "Salt Lake City, UT", "West Jordan, UT": "Salt Lake City, UT", "Orem, UT": "Provo, UT",
        "Sandy, UT": "Salt Lake City, UT", "Layton, UT": "Ogden, UT", "South Jordan, UT": "Salt Lake City, UT",
        "Lehi, UT": "Provo, UT", "Millcreek, UT": "Salt Lake City, UT", "Taylorsville, UT": "Salt Lake City, UT",

        # --- KANSAS ---
        "Overland Park, KS": "Kansas City, MO", "Kansas City, KS": "Kansas City, MO", "Olathe, KS": "Kansas City, MO",
        "Shawnee, KS": "Kansas City, MO", "Lenexa, KS": "Kansas City, MO",

        # --- OKLAHOMA ---
        "Broken Arrow, OK": "Tulsa, OK", "Norman, OK": "Oklahoma City, OK", "Edmond, OK": "Oklahoma City, OK",
        "Moore, OK": "Oklahoma City, OK", "Midwest City, OK": "Oklahoma City, OK",

        # --- CONNECTICUT ---
        "Stamford, CT": "Bridgeport, CT", "Waterbury, CT": "New Haven, CT", "Norwalk, CT": "Bridgeport, CT",
        "Danbury, CT": "Bridgeport, CT", "New Britain, CT": "Hartford, CT", "Greenwich, CT": "Bridgeport, CT",
        "Fairfield, CT": "Bridgeport, CT", "Bristol, CT": "Hartford, CT", "Meriden, CT": "New Haven, CT"
    }

    lookup_db = {}
    
    # Process Base
    for city, rpp in base_rpp.items():
        if city == "US National Average":
            st_code = "US"
            tax_prof = "prog_med"
        else:
            st_code = city.split(", ")[1].strip()
            if st_code == "DC": tax_prof = "prog_high"
            else: tax_prof = STATE_TAX_MAP.get(st_code, "prog_med")
        
        local_tax = LOCAL_TAX_OVERRIDES.get(city, 0.0)
        lookup_db[city] = {
            "rpp": rpp, "tax_profile": tax_prof, 
            "local_tax": local_tax, "source": "Primary Data"
        }

    # Process Suburbs
    for suburb, parent in suburb_map.items():
        if parent in base_rpp:
            rpp = base_rpp[parent]
            st_code = suburb.split(", ")[1].strip()
            if st_code == "DC": tax_prof = "prog_high"
            else: tax_prof = STATE_TAX_MAP.get(st_code, "prog_med")
            local_tax = LOCAL_TAX_OVERRIDES.get(suburb, 0.0)
            lookup_db[suburb] = {
                "rpp": rpp, "tax_profile": tax_prof, 
                "local_tax": local_tax, "source": f"Mapped to {parent}"
            }
            
    return lookup_db

CITY_DB = load_data_v12()
ALL_CITIES = sorted(list(CITY_DB.keys()))

# --- 3. LOGIC & UI HELPERS ---

def estimate_state_tax(gross, profile):
    if profile == "none": return 0.0
    if profile == "flat_low": return gross * 0.0307
    if profile == "flat_med": return gross * 0.0495
    if profile == "prog_med": return gross * (0.0575 * (gross / (gross + 50000)))
    if profile == "prog_high": return gross * (0.09 * (gross / (gross + 75000)))
    return 0.0

def get_tax_breakdown(gross, city_name):
    data = CITY_DB.get(city_name)
    if not data: return None
    
    std_deduction = 14600
    taxable = max(0, gross - std_deduction)
    brackets = [(11600, 0.10), (47150, 0.12), (100525, 0.22), (191950, 0.24), (243725, 0.32), (609350, 0.35), (float('inf'), 0.37)]
    fed_tax = 0
    prev_limit = 0
    for limit, rate in brackets:
        if taxable > prev_limit:
            amt = min(limit, taxable) - prev_limit
            fed_tax += amt * rate
            prev_limit = limit
        else: break
            
    fica = gross * 0.0765
    state_tax = estimate_state_tax(gross, data['tax_profile'])
    local_tax = gross * data['local_tax']
    total_tax = fed_tax + fica + state_tax + local_tax
    
    return {
        "gross": gross, "fed": fed_tax, "fica": fica, "state": state_tax, 
        "local": local_tax, "total_tax": total_tax, "net": gross - total_tax,
        "source": data['source']
    }

def reverse_gross_complex(target_net, city_name):
    low, high = target_net, target_net * 3.0
    for _ in range(50):
        mid = (low + high) / 2
        net = get_tax_breakdown(mid, city_name)["net"]
        if abs(net - target_net) < 1: return mid
        elif net < target_net: low = mid
        else: high = mid
    return mid

def get_index(city_list, target):
    if target in city_list: return city_list.index(target)
    return 0

def display_breakdown_step_1(details, city):
    with st.expander(f"Step 1: Tax Breakdown for {city}", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Federal", f"${details['fed']:,.0f}")
        c2.metric("State", f"${details['state']:,.0f}")
        c3.metric("Local", f"${details['local']:,.0f}")
        c4.metric("FICA", f"${details['fica']:,.0f}")
        st.caption(f"Gross: ${details['gross']:,.0f} ➡️ **Net Pay: ${details['net']:,.0f}**")
        st.caption(f"Source: {details['source']}")

def display_breakdown_step_2(base_city, target_city, base_rpp, target_rpp):
    multiplier = target_rpp / base_rpp
    with st.expander("Step 2: Cost of Living Adjustment", expanded=False):
        st.write(f"We compare the Regional Price Parity (RPP) of both cities.")
        st.write(f"* **{base_city} RPP:** {base_rpp}")
        st.write(f"* **{target_city} RPP:** {target_rpp}")
        st.info(f"**The Multiplier:** Living in {target_city} is **{multiplier:.2f}x** the cost of {base_city}.")

# --- 4. MAIN UI ---

st.title("💰 Salary AI: The Complete Edition")

col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🥊 Head-to-Head"): st.session_state.mode = 'h2h'
with col2:
    if st.button("🗽 Convert to NYC"): st.session_state.mode = 'nyc'
with col3:
    if st.button("🗺️ Convert to Any"): st.session_state.mode = 'any'

if 'mode' not in st.session_state: st.session_state.mode = 'h2h'
st.divider()

if st.session_state.mode == 'h2h':
    st.subheader("Compare Purchasing Power")
    c1, c2 = st.columns(2)
    with c1:
        city_a = st.selectbox("Base City", ALL_CITIES, index=get_index(ALL_CITIES, "Waco, TX"))
        salary_a = st.number_input("Salary A", value=85000, step=1000)
    with c2:
        city_b = st.selectbox("Comparison City", ALL_CITIES, index=get_index(ALL_CITIES, "Jacksonville, FL"))
        salary_b = st.number_input("Salary B", value=95000, step=1000)
        
    if st.button("Analyze Difference"):
        d_a = get_tax_breakdown(salary_a, city_a)
        d_b = get_tax_breakdown(salary_b, city_b)
        rpp_a = CITY_DB[city_a]['rpp']
        rpp_b = CITY_DB[city_b]['rpp']
        
        adj_net_b = d_b['net'] * (rpp_a / rpp_b)
        delta = adj_net_b - d_a['net']
        
        st.metric(f"Real Value of {city_b} offer in {city_a} dollars", f"${adj_net_b:,.0f}", delta=f"${delta:,.0f}")
        
        if adj_net_b > d_a['net']: st.success(f"**Winner: {city_b}**")
        else: st.error(f"**Winner: {city_a}**")
            
        st.markdown("### 📝 Calculation Steps")
        display_breakdown_step_1(d_a, city_a)
        display_breakdown_step_1(d_b, city_b)
        display_breakdown_step_2(city_b, city_a, rpp_b, rpp_a)
        
        with st.expander("Step 3: Final Comparison Logic"):
            st.write(f"We take the Net Income of {city_b} (${d_b['net']:,.0f}) and multiply it by the ratio of costs ({rpp_a}/{rpp_b}).")

elif st.session_state.mode == 'nyc':
    st.subheader("NYC Converter")
    c1, c2 = st.columns(2)
    with c1:
        city_curr = st.selectbox("Current City", ALL_CITIES, index=get_index(ALL_CITIES, "Plano, TX"))
    with c2:
        sal_curr = st.number_input("Current Salary", value=100000, step=1000)
        
    if st.button("Calculate NYC Equivalent"):
        d_curr = get_tax_breakdown(sal_curr, city_curr)
        rpp_curr = CITY_DB[city_curr]['rpp']
        rpp_nyc = CITY_DB["New York, NY"]['rpp']
        
        needed_net = d_curr['net'] * (rpp_nyc / rpp_curr)
        needed_gross = reverse_gross_complex(needed_net, "New York, NY")
        d_nyc = get_tax_breakdown(needed_gross, "New York, NY")
        
        st.metric("Required NYC Gross Salary", f"${needed_gross:,.0f}")
        
        st.markdown("### 📝 Calculation Steps")
        display_breakdown_step_1(d_curr, city_curr)
        display_breakdown_step_2(city_curr, "New York, NY", rpp_curr, rpp_nyc)
        
        with st.expander("Step 3: The Target Net Income"):
            st.write(f"To have the same buying power in NYC, you need a **Net Income** of **${needed_net:,.0f}**.")
            
        with st.expander("Step 4: Reverse Tax Calculation"):
            st.write(f"We calculated what Gross Salary is needed to produce ${needed_net:,.0f} net, accounting for NYC's specific tax burden:")
            st.write(f"* Federal: ${d_nyc['fed']:,.0f}")
            st.write(f"* State: ${d_nyc['state']:,.0f}")
            st.write(f"* **City Tax:** ${d_nyc['local']:,.0f}")
            st.write(f"* FICA: ${d_nyc['fica']:,.0f}")

elif st.session_state.mode == 'any':
    st.subheader("Relocation Calculator")
    c1, c2, c3 = st.columns(3)
    with c1:
        city_s = st.selectbox("From", ALL_CITIES, index=get_index(ALL_CITIES, "Jacksonville, FL"))
    with c2:
        sal_s = st.number_input("Salary", value=120000, step=1000)
    with c3:
        city_e = st.selectbox("To", ALL_CITIES, index=get_index(ALL_CITIES, "Austin, TX"))
        
    if st.button("Calculate Requirement"):
        d_s = get_tax_breakdown(sal_s, city_s)
        rpp_s = CITY_DB[city_s]['rpp']
        rpp_e = CITY_DB[city_e]['rpp']
        
        target_net = d_s['net'] * (rpp_e / rpp_s)
        needed_gross = reverse_gross_complex(target_net, city_e)
        d_e = get_tax_breakdown(needed_gross, city_e)
        
        st.metric("Required Gross Salary", f"${needed_gross:,.0f}")
        
        st.markdown("### 📝 Calculation Steps")
        display_breakdown_step_1(d_s, city_s)
        display_breakdown_step_2(city_s, city_e, rpp_s, rpp_e)
        
        with st.expander(f"Step 3: Taxes in {city_e}"):
             st.write(f"To keep your lifestyle, you need a Net Pay of **${target_net:,.0f}**.")
             st.write(f"To get that, you need a Gross of **${needed_gross:,.0f}**, because you will pay:")
             st.write(f"* Federal: ${d_e['fed']:,.0f}")
             st.write(f"* State: ${d_e['state']:,.0f}")
             st.write(f"* Local: ${d_e['local']:,.0f}")