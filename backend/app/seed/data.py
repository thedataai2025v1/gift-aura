"""Static seed data for local/dev environments, matching the GiftAura mockups."""

CATEGORIES = [
    {"slug": "birthday-gifts", "name": "Birthday gifts", "icon": "ti-cake", "color_hex": "#A32D2D", "sort_order": 1},
    {"slug": "anniversary-gifts", "name": "Anniversary gifts", "icon": "ti-heart", "color_hex": "#C2185B", "sort_order": 2},
    {"slug": "wedding-gifts", "name": "Wedding gifts", "icon": "ti-rings", "color_hex": "#3949AB", "sort_order": 3},
    {"slug": "festival-gifts", "name": "Festival gifts", "icon": "ti-star", "color_hex": "#F9A825", "sort_order": 4},
    {"slug": "personalized-gifts", "name": "Personalized gifts", "icon": "ti-pencil", "color_hex": "#2E7D32", "sort_order": 5},
    {"slug": "corporate-gifts", "name": "Corporate gifts", "icon": "ti-briefcase", "color_hex": "#7B1FA2", "sort_order": 6},
]

TAGS = ["Birthday", "Anniversary", "Wedding", "Festival", "Personalized", "Corporate", "Gift wrapped", "Free delivery"]

COUPONS = [
    {
        "code": "GIFT10",
        "description": "First order special — 10% off on orders above ₹499",
        "discount_type": "percent",
        "discount_value": 10,
        "min_order_value": 499,
        "max_discount_amount": None,
        "usage_limit_total": None,
        "usage_limit_per_user": 1,
        "validity_days": 365,
    },
]

PRODUCTS = [
    # Birthday gifts
    {
        "category_slug": "birthday-gifts",
        "name": "Birthday gift hamper — chocolate & flowers",
        "slug": "birthday-gift-hamper-chocolate-flowers",
        "description": (
            "A beautiful birthday hamper with premium chocolates, a handwritten card, and a bouquet of "
            "fresh flowers. Delivered in an elegant gift box with ribbon."
        ),
        "base_price": 799, "compare_at_price": 999, "stock_quantity": 40, "is_featured": True,
        "tags": ["Birthday", "Gift wrapped", "Free delivery"],
    },
    {
        "category_slug": "birthday-gifts", "name": "Birthday hamper", "slug": "birthday-hamper",
        "description": "A festive birthday hamper packed with treats, chocolates, and a celebratory card.",
        "base_price": 799, "compare_at_price": 999, "stock_quantity": 35,
        "tags": ["Birthday", "Gift wrapped"],
    },
    {
        "category_slug": "birthday-gifts", "name": "Birthday cake box", "slug": "birthday-cake-box",
        "description": "A rich, freshly baked cake box perfect for birthday celebrations, delivered chilled.",
        "base_price": 599, "compare_at_price": 799, "stock_quantity": 25,
        "tags": ["Birthday", "Free delivery"],
    },
    {
        "category_slug": "birthday-gifts", "name": "Roses & chocolates", "slug": "roses-and-chocolates",
        "description": "A classic combo of fresh roses and assorted chocolates for any birthday surprise.",
        "base_price": 449, "compare_at_price": 599, "stock_quantity": 50,
        "tags": ["Birthday", "Gift wrapped"],
    },
    {
        "category_slug": "birthday-gifts", "name": "Surprise gift set", "slug": "surprise-gift-set",
        "description": "A curated surprise box of goodies, perfect for a memorable birthday reveal.",
        "base_price": 899, "compare_at_price": 1199, "stock_quantity": 20,
        "tags": ["Birthday", "Gift wrapped", "Free delivery"],
    },
    # Anniversary gifts
    {
        "category_slug": "anniversary-gifts", "name": "Anniversary couple box", "slug": "anniversary-couple-box",
        "description": "A romantic couple's gift box with keepsakes, chocolates, and a personalized note.",
        "base_price": 1299, "compare_at_price": 1599, "stock_quantity": 30, "is_featured": True,
        "tags": ["Anniversary", "Gift wrapped", "Free delivery"],
    },
    {
        "category_slug": "anniversary-gifts", "name": "Couple mug set", "slug": "couple-mug-set",
        "description": "A matching pair of ceramic mugs, a sweet everyday reminder of your anniversary.",
        "base_price": 549, "compare_at_price": 699, "stock_quantity": 45,
        "tags": ["Anniversary"],
    },
    {
        "category_slug": "anniversary-gifts", "name": "Anniversary candle hamper", "slug": "anniversary-candle-hamper",
        "description": "Scented candles and a keepsake box, perfect for a cozy anniversary evening.",
        "base_price": 699, "compare_at_price": 899, "stock_quantity": 28,
        "tags": ["Anniversary", "Gift wrapped"],
    },
    {
        "category_slug": "anniversary-gifts", "name": "Love letter photo album", "slug": "love-letter-photo-album",
        "description": "A handcrafted photo album to preserve your favorite memories together.",
        "base_price": 799, "compare_at_price": 999, "stock_quantity": 22,
        "tags": ["Anniversary", "Personalized"],
    },
    # Wedding gifts
    {
        "category_slug": "wedding-gifts", "name": "Wedding gift hamper", "slug": "wedding-gift-hamper",
        "description": "An elegant wedding hamper with premium sweets and a congratulatory card.",
        "base_price": 1499, "compare_at_price": 1899, "stock_quantity": 18,
        "tags": ["Wedding", "Gift wrapped", "Free delivery"],
    },
    {
        "category_slug": "wedding-gifts", "name": "Silver plated gift set", "slug": "silver-plated-gift-set",
        "description": "A traditional silver plated gift set, a timeless wedding present.",
        "base_price": 1999, "compare_at_price": 2499, "stock_quantity": 12,
        "tags": ["Wedding"],
    },
    {
        "category_slug": "wedding-gifts", "name": "Wedding photo frame", "slug": "wedding-photo-frame",
        "description": "A beautifully designed photo frame to celebrate the big day.",
        "base_price": 599, "compare_at_price": 799, "stock_quantity": 33,
        "tags": ["Wedding", "Personalized"],
    },
    {
        "category_slug": "wedding-gifts", "name": "Couple dinner set", "slug": "couple-dinner-set",
        "description": "An elegant dinnerware set for two, perfect for newlyweds.",
        "base_price": 1299, "compare_at_price": 1599, "stock_quantity": 15,
        "tags": ["Wedding", "Gift wrapped"],
    },
    # Festival gifts
    {
        "category_slug": "festival-gifts", "name": "Diwali gift hamper", "slug": "diwali-gift-hamper",
        "description": "A festive Diwali hamper with sweets, dry fruits, and diyas.",
        "base_price": 1499, "compare_at_price": 1999, "stock_quantity": 40, "is_featured": True,
        "tags": ["Festival", "Gift wrapped", "Free delivery"],
    },
    {
        "category_slug": "festival-gifts", "name": "Festival dry fruit box", "slug": "festival-dry-fruit-box",
        "description": "A premium assortment of dry fruits, beautifully packaged for any festival.",
        "base_price": 899, "compare_at_price": 1099, "stock_quantity": 38,
        "tags": ["Festival"],
    },
    {
        "category_slug": "festival-gifts", "name": "Rakhi gift combo", "slug": "rakhi-gift-combo",
        "description": "A thoughtful Rakhi combo with sweets and a keepsake for your sibling.",
        "base_price": 599, "compare_at_price": 799, "stock_quantity": 42,
        "tags": ["Festival", "Gift wrapped"],
    },
    {
        "category_slug": "festival-gifts", "name": "Holi color hamper", "slug": "holi-color-hamper",
        "description": "A vibrant Holi hamper with organic colors, sweets, and snacks.",
        "base_price": 449, "compare_at_price": 599, "stock_quantity": 50,
        "tags": ["Festival", "Free delivery"],
    },
    # Personalized gifts
    {
        "category_slug": "personalized-gifts", "name": "Personalized photo frame", "slug": "personalized-photo-frame",
        "description": "A custom-engraved photo frame, personalized with names and a special date.",
        "base_price": 499, "compare_at_price": 699, "stock_quantity": 36, "is_featured": True,
        "tags": ["Personalized", "Gift wrapped"],
    },
    {
        "category_slug": "personalized-gifts", "name": "Custom photo mug", "slug": "custom-photo-mug",
        "description": "Print your favorite photo on a high-quality ceramic mug.",
        "base_price": 349, "compare_at_price": 499, "stock_quantity": 60,
        "tags": ["Personalized"],
    },
    {
        "category_slug": "personalized-gifts", "name": "Engraved keychain", "slug": "engraved-keychain",
        "description": "A durable metal keychain engraved with a name or short message.",
        "base_price": 249, "compare_at_price": 349, "stock_quantity": 70,
        "tags": ["Personalized"],
    },
    {
        "category_slug": "personalized-gifts", "name": "Personalized cushion", "slug": "personalized-cushion",
        "description": "A soft cushion printed with your favorite photo or message.",
        "base_price": 599, "compare_at_price": 799, "stock_quantity": 30,
        "tags": ["Personalized", "Gift wrapped"],
    },
    # Corporate gifts
    {
        "category_slug": "corporate-gifts", "name": "Premium gift box", "slug": "premium-gift-box",
        "description": "A premium corporate gift box with curated gourmet items.",
        "base_price": 1199, "compare_at_price": 1499, "stock_quantity": 25,
        "tags": ["Corporate", "Gift wrapped"],
    },
    {
        "category_slug": "corporate-gifts", "name": "Corporate hamper", "slug": "corporate-hamper",
        "description": "An impressive hamper suited for corporate gifting occasions.",
        "base_price": 1799, "compare_at_price": 2199, "stock_quantity": 16,
        "tags": ["Corporate", "Free delivery"],
    },
    {
        "category_slug": "corporate-gifts", "name": "Branded desk organizer", "slug": "branded-desk-organizer",
        "description": "A sleek desk organizer, customizable with your company branding.",
        "base_price": 899, "compare_at_price": 1099, "stock_quantity": 30,
        "tags": ["Corporate", "Personalized"],
    },
    {
        "category_slug": "corporate-gifts", "name": "Executive pen set", "slug": "executive-pen-set",
        "description": "An elegant pen set, a classic gift for colleagues and clients.",
        "base_price": 699, "compare_at_price": 899, "stock_quantity": 40,
        "tags": ["Corporate"],
    },
]

ADMIN_USER = {
    "email": "admin@giftaura.in",
    "full_name": "GiftAura Admin",
    "phone": "+919876543210",
}
