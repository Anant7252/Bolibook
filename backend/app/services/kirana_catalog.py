from typing import Dict, List, Optional, Tuple
from decimal import Decimal

# Comprehensive Kirana Grocery Catalog with Hindi / Hinglish / English aliases
KIRANA_ITEMS_CATALOG: Dict[str, Dict[str, any]] = {
    "shakkar": {
        "display_name": "Shakkar (Sugar / चीनी)",
        "hindi_name": "चीनी / शक्कर",
        "aliases": ["sugar", "chini", "cheeni", "shakkar", "bura", "khand", "genie", "jini"],
        "default_unit": "kg",
        "typical_price_per_unit": Decimal("44.00")
    },
    "chawal": {
        "display_name": "Chawal (Rice / चावल)",
        "hindi_name": "चावल",
        "aliases": ["rice", "chawal", "basmati", "dawat", "kolam", "sona masoori", "tukda chawal"],
        "default_unit": "kg",
        "typical_price_per_unit": Decimal("60.00")
    },
    "aata": {
        "display_name": "Aata (Flour / आटा)",
        "hindi_name": "आटा",
        "aliases": ["aata", "atta", "flour", "wheat", "wheat flour", "aashirvaad", "gehu aata", "maida", "suji", "sooji", "besan"],
        "default_unit": "kg",
        "typical_price_per_unit": Decimal("40.00")
    },
    "tel": {
        "display_name": "Tel (Cooking Oil / तेल)",
        "hindi_name": "तेल",
        "aliases": ["tel", "oil", "cooking oil", "mustard oil", "sarson tel", "refined", "refined oil", "fortune", "sunflower oil", "soyabean oil"],
        "default_unit": "liter",
        "typical_price_per_unit": Decimal("140.00")
    },
    "namak": {
        "display_name": "Namak (Salt / नमक)",
        "hindi_name": "नमक",
        "aliases": ["namak", "salt", "tata namak", "sendha namak", "kala namak", "iodised salt"],
        "default_unit": "packet",
        "typical_price_per_unit": Decimal("25.00")
    },
    "chai": {
        "display_name": "Chai (Tea / चाय)",
        "hindi_name": "चाय",
        "aliases": ["chai", "tea", "chai patti", "patti", "tea leaves", "red label", "taj mahal", "tata tea", "wagh bakri"],
        "default_unit": "packet",
        "typical_price_per_unit": Decimal("120.00")
    },
    "dhaniya": {
        "display_name": "Dhaniya (धनिया)",
        "hindi_name": "धनिया",
        "aliases": ["dhaniya", "coriander", "dhaniya powder", "hara dhaniya", "sabut dhaniya"],
        "default_unit": "packet",
        "typical_price_per_unit": Decimal("40.00")
    },
    "sabzi": {
        "display_name": "Sabzi (Vegetables / सब्जी)",
        "hindi_name": "सब्जी",
        "aliases": ["sabzi", "sabji", "vegetables", "aloo", "potato", "pyaz", "onion", "tamatar", "tomato", "adrak", "ginger", "lehsun", "garlic", "hari mirch"],
        "default_unit": "kg",
        "typical_price_per_unit": Decimal("30.00")
    },
    "doodh": {
        "display_name": "Doodh (Milk / दूध)",
        "hindi_name": "दूध",
        "aliases": ["doodh", "milk", "amul", "amul doodh", "toned milk", "full cream", "dahi", "curd", "paneer", "chaach"],
        "default_unit": "liter",
        "typical_price_per_unit": Decimal("66.00")
    },
    "dal": {
        "display_name": "Dal (Pulses / दाल)",
        "hindi_name": "दाल",
        "aliases": ["dal", "daal", "pulses", "toor dal", "arhar dal", "moong dal", "chana dal", "urad dal", "masoor dal", "rajma", "chhole", "kabuli chana"],
        "default_unit": "kg",
        "typical_price_per_unit": Decimal("130.00")
    },
    "ghee": {
        "display_name": "Ghee (घी)",
        "hindi_name": "शुद्ध घी",
        "aliases": ["ghee", "desi ghee", "amul ghee", "patanjali ghee", "dalda", "butter", "makhan"],
        "default_unit": "kg",
        "typical_price_per_unit": Decimal("550.00")
    },
    "sabun": {
        "display_name": "Sabun / Surf (Soap & Detergent)",
        "hindi_name": "साबुन / सर्फ",
        "aliases": ["sabun", "soap", "surf", "detergent", "rin", "wheel", "tide", "surf excel", "lifebuoy", "lux", "dettol", "vim bar", "dishwash", "shampoo", "toothpaste", "colgate"],
        "default_unit": "piece",
        "typical_price_per_unit": Decimal("35.00")
    },
    "masale": {
        "display_name": "Masale (Spices / मसाले)",
        "hindi_name": "मसाले",
        "aliases": ["masala", "masale", "haldi", "turmeric", "mirch", "lal mirch", "chilli", "dhaniya", "coriander", "jeera", "cumin", "garam masala", "hing", "rai", "methi", "saunf"],
        "default_unit": "packet",
        "typical_price_per_unit": Decimal("45.00")
    },
    "biscuit": {
        "display_name": "Biscuit / Snacks (बिस्कुट)",
        "hindi_name": "बिस्कुट व स्नैक्स",
        "aliases": ["biscuit", "biscuits", "parle-g", "parle g", "good day", "marie gold", "rusk", "toast", "namkeen", "maggi", "noodles", "chips"],
        "default_unit": "packet",
        "typical_price_per_unit": Decimal("20.00")
    },
    "sabzi": {
        "display_name": "Aloo / Pyaz / Sabzi (Vegetables)",
        "hindi_name": "आलू / प्याज / सब्जी",
        "aliases": ["aloo", "potato", "pyaz", "onion", "tamatar", "tomato", "adrak", "ginger", "lehsun", "garlic", "hari mirch", "sabzi"],
        "default_unit": "kg",
        "typical_price_per_unit": Decimal("30.00")
    }
}

def match_kirana_item(query: str) -> Optional[Tuple[str, Dict[str, any]]]:
    """
    Matches any word or phrase (e.g. 'sugar', 'chini', 'cheeni', 'mustard oil')
    to its canonical kirana grocery catalog entry.
    """
    clean_q = query.lower().strip()
    for cat_key, cat_val in KIRANA_ITEMS_CATALOG.items():
        if clean_q == cat_key:
            return cat_key, cat_val
        for alias in cat_val["aliases"]:
            if alias == clean_q or alias in clean_q or clean_q in alias:
                return cat_key, cat_val
    return None
