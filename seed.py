import random
from datetime import datetime, timezone
from typing import List, Dict, Any

from backend.database import get_connection, init_db
from backend.assets_generator import generate_all_assets
from backend.auth import hash_password

CLUBS: List[Dict[str, Any]] = [
    {
        "id": "pyramids", "fotmob_id": 517894, "name_en": "Pyramids FC", "name_ar": "بيراميدز", "short_en": "PYR",
        "city_en": "Cairo", "city_ar": "القاهرة", "stadium_en": "30 June Stadium", "stadium_ar": "ملعب 30 يونيو",
        "primary_color": "#0EA5E9", "secondary_color": "#0F2B5B", "accent_color": "#38BDF8", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Puma", "kit_pattern": "pyramids_2627",
        "kit_description": "2026/27 Sky & Royal Blue geometric pyramid weave",
        "gk_primary": "#F59E0B", "gk_secondary": "#78350F",
        "played": 11, "won": 11, "drawn": 0, "lost": 0, "gf": 24, "ga": 5, "pts": 33, "fdr_rating": 5,
    },
    {
        "id": "alahly", "fotmob_id": 101745, "name_en": "Al Ahly", "name_ar": "الأهلي", "short_en": "AHL",
        "city_en": "Cairo", "city_ar": "القاهرة", "stadium_en": "Cairo International Stadium", "stadium_ar": "ستاد القاهرة الدولي",
        "primary_color": "#C8102E", "secondary_color": "#D4AF37", "accent_color": "#111827", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Adidas", "kit_pattern": "ahly_2627",
        "kit_description": "2026/27 Crimson Red with tonal stripes & black Adidas trim",
        "gk_primary": "#10B981", "gk_secondary": "#064E3B",
        "played": 11, "won": 8, "drawn": 2, "lost": 1, "gf": 23, "ga": 8, "pts": 26, "fdr_rating": 5,
    },
    {
        "id": "zamalek", "fotmob_id": 80591, "name_en": "Zamalek SC", "name_ar": "الزمالك", "short_en": "ZAM",
        "city_en": "Giza", "city_ar": "الجيزة", "stadium_en": "Cairo International Stadium", "stadium_ar": "ستاد القاهرة الدولي",
        "primary_color": "#F8FAFC", "secondary_color": "#DC2626", "accent_color": "#111827", "text_on_primary": "#0F172A",
        "kit_manufacturer": "Nike", "kit_pattern": "zamalek_2627",
        "kit_description": "2026/27 Classic White with stepped double crimson chest bands",
        "gk_primary": "#7C3AED", "gk_secondary": "#DDD6FE",
        "played": 11, "won": 7, "drawn": 2, "lost": 2, "gf": 19, "ga": 9, "pts": 23, "fdr_rating": 4,
    },
    {
        "id": "zed", "fotmob_id": 585662, "name_en": "ZED FC", "name_ar": "زد", "short_en": "ZED",
        "city_en": "Giza", "city_ar": "الجيزة", "stadium_en": "Cairo International Stadium", "stadium_ar": "ستاد القاهرة الدولي",
        "primary_color": "#047857", "secondary_color": "#F59E0B", "accent_color": "#064E3B", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Umbro", "kit_pattern": "chevron",
        "kit_description": "2026/27 Emerald Green with amber gold chevron",
        "gk_primary": "#EC4899", "gk_secondary": "#831843",
        "played": 11, "won": 6, "drawn": 3, "lost": 2, "gf": 18, "ga": 10, "pts": 21, "fdr_rating": 4,
    },
    {
        "id": "ceramica", "fotmob_id": 608449, "name_en": "Ceramica Cleopatra", "name_ar": "سيراميكا كليوباترا", "short_en": "CER",
        "city_en": "Giza", "city_ar": "الجيزة", "stadium_en": "Arab Contractors Stadium", "stadium_ar": "ستاد المقاولون العرب",
        "primary_color": "#7C2D12", "secondary_color": "#FBBF24", "accent_color": "#451A03", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Kelme", "kit_pattern": "chest_band",
        "kit_description": "2026/27 Terracotta Maroon with Cleopatra gold chest band",
        "gk_primary": "#06B6D4", "gk_secondary": "#164E63",
        "played": 11, "won": 5, "drawn": 4, "lost": 2, "gf": 15, "ga": 10, "pts": 19, "fdr_rating": 4,
    },
    {
        "id": "almasry", "fotmob_id": 101762, "name_en": "Al Masry", "name_ar": "المصري", "short_en": "MAS",
        "city_en": "Port Said", "city_ar": "بورسعيد", "stadium_en": "Suez Canal Stadium", "stadium_ar": "ستاد هيئة قناة السويس",
        "primary_color": "#15803D", "secondary_color": "#FFFFFF", "accent_color": "#052E16", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Puma", "kit_pattern": "sash",
        "kit_description": "2026/27 Port Said Green with crisp white diagonal sash",
        "gk_primary": "#F97316", "gk_secondary": "#7C2D12",
        "played": 11, "won": 5, "drawn": 3, "lost": 3, "gf": 14, "ga": 11, "pts": 18, "fdr_rating": 3,
    },
    {
        "id": "smouha", "fotmob_id": 205189, "name_en": "Smouha SC", "name_ar": "سموحة", "short_en": "SMO",
        "city_en": "Alexandria", "city_ar": "الإسكندرية", "stadium_en": "Borg El Arab Stadium", "stadium_ar": "ستاد برج العرب",
        "primary_color": "#1D4ED8", "secondary_color": "#93C5FD", "accent_color": "#1E3A8A", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Macron", "kit_pattern": "tonal_wave",
        "kit_description": "2026/27 Mediterranean Blue with coastal wave texture",
        "gk_primary": "#EAB308", "gk_secondary": "#713F12",
        "played": 11, "won": 5, "drawn": 2, "lost": 4, "gf": 12, "ga": 11, "pts": 17, "fdr_rating": 3,
    },
    {
        "id": "ittihad", "fotmob_id": 101766, "name_en": "Al Ittihad Alexandria", "name_ar": "الاتحاد السكندري", "short_en": "ITT",
        "city_en": "Alexandria", "city_ar": "الإسكندرية", "stadium_en": "Alexandria Stadium", "stadium_ar": "ستاد الإسكندرية",
        "primary_color": "#166534", "secondary_color": "#E2E8F0", "accent_color": "#064E3B", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Kappa", "kit_pattern": "stripes",
        "kit_description": "2026/27 Alexandrian Forest Green & White vertical stripes",
        "gk_primary": "#E11D48", "gk_secondary": "#881337",
        "played": 11, "won": 4, "drawn": 4, "lost": 3, "gf": 12, "ga": 10, "pts": 16, "fdr_rating": 3,
    },
    {
        "id": "nbe", "fotmob_id": 687954, "name_en": "National Bank SC", "name_ar": "البنك الأهلي", "short_en": "NBE",
        "city_en": "Cairo", "city_ar": "القاهرة", "stadium_en": "Cairo International Stadium", "stadium_ar": "ستاد القاهرة الدولي",
        "primary_color": "#B45309", "secondary_color": "#14532D", "accent_color": "#F59E0B", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Diadora", "kit_pattern": "hoops",
        "kit_description": "2026/27 Burnt Amber Gold with dark forest hoops",
        "gk_primary": "#0EA5E9", "gk_secondary": "#0C4A6E",
        "played": 11, "won": 4, "drawn": 4, "lost": 3, "gf": 13, "ga": 12, "pts": 16, "fdr_rating": 3,
    },
    {
        "id": "enppi", "fotmob_id": 101754, "name_en": "ENPPI", "name_ar": "إنبي", "short_en": "ENP",
        "city_en": "Cairo", "city_ar": "القاهرة", "stadium_en": "Petrosport Stadium", "stadium_ar": "ملعب بتروسبورت",
        "primary_color": "#0369A1", "secondary_color": "#E0F2FE", "accent_color": "#0C4A6E", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Tempo", "kit_pattern": "chevron",
        "kit_description": "2026/27 Petroleum Blue with ice-blue chest chevron",
        "gk_primary": "#84CC16", "gk_secondary": "#365314",
        "played": 11, "won": 4, "drawn": 3, "lost": 4, "gf": 11, "ga": 11, "pts": 15, "fdr_rating": 3,
    },
    {
        "id": "wadidegla", "fotmob_id": 205190, "name_en": "Wadi Degla SC", "name_ar": "وادي دجلة", "short_en": "WDG",
        "city_en": "Cairo", "city_ar": "القاهرة", "stadium_en": "Al Salam Stadium", "stadium_ar": "ستاد السلام",
        "primary_color": "#CA8A04", "secondary_color": "#111827", "accent_color": "#FACC15", "text_on_primary": "#111827",
        "kit_manufacturer": "Joma", "kit_pattern": "stripes",
        "kit_description": "2026/27 Degla Gold & Onyx Black stripes",
        "gk_primary": "#0D9488", "gk_secondary": "#134E4A",
        "played": 11, "won": 3, "drawn": 5, "lost": 3, "gf": 11, "ga": 12, "pts": 14, "fdr_rating": 2,
    },
    {
        "id": "modernsport", "fotmob_id": 797212, "name_en": "Modern Sport FC", "name_ar": "مودرن سبورت", "short_en": "MOD",
        "city_en": "Cairo", "city_ar": "القاهرة", "stadium_en": "Cairo International Stadium", "stadium_ar": "ستاد القاهرة الدولي",
        "primary_color": "#DC2626", "secondary_color": "#1E293B", "accent_color": "#F87171", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Macron", "kit_pattern": "raglan",
        "kit_description": "2026/27 Scarlet Red with dark slate raglan sleeves",
        "gk_primary": "#6366F1", "gk_secondary": "#312E81",
        "played": 11, "won": 3, "drawn": 5, "lost": 3, "gf": 9, "ga": 10, "pts": 14, "fdr_rating": 2,
    },
    {
        "id": "abugir", "fotmob_id": 316504, "name_en": "Abu Qir Lel Asmeda", "name_ar": "أبو قير للأسمدة", "short_en": "ABQ",
        "city_en": "Alexandria", "city_ar": "الإسكندرية", "stadium_en": "Harras El Hodoud Stadium", "stadium_ar": "ستاد حرس الحدود",
        "primary_color": "#0F766E", "secondary_color": "#99F6E4", "accent_color": "#134E4A", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Kappa", "kit_pattern": "tonal_wave",
        "kit_description": "2026/27 Deep Harbour Teal with seafoam wave trim",
        "gk_primary": "#F43F5E", "gk_secondary": "#881337",
        "played": 11, "won": 3, "drawn": 4, "lost": 4, "gf": 10, "ga": 12, "pts": 13, "fdr_rating": 2,
    },
    {
        "id": "talaea", "fotmob_id": 101747, "name_en": "Tala'ea El Gaish", "name_ar": "طلائع الجيش", "short_en": "TGS",
        "city_en": "Cairo", "city_ar": "القاهرة", "stadium_en": "Gehaz El Reyada Stadium", "stadium_ar": "ستاد جهاز الرياضة",
        "primary_color": "#991B1B", "secondary_color": "#F8FAFC", "accent_color": "#D4AF37", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Kelme", "kit_pattern": "raglan",
        "kit_description": "2026/27 Military Crimson with crisp white sleeves",
        "gk_primary": "#14B8A6", "gk_secondary": "#115E59",
        "played": 11, "won": 3, "drawn": 4, "lost": 4, "gf": 9, "ga": 12, "pts": 13, "fdr_rating": 2,
    },
    {
        "id": "elgouna", "fotmob_id": 178268, "name_en": "El Gouna", "name_ar": "الجونة", "short_en": "GOU",
        "city_en": "Hurghada", "city_ar": "الغردقة", "stadium_en": "Khaled Bichara Stadium", "stadium_ar": "ملعب خالد بشارة",
        "primary_color": "#0284C7", "secondary_color": "#FDE047", "accent_color": "#0369A1", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Puma", "kit_pattern": "tonal_wave",
        "kit_description": "2026/27 Red Sea Azure with sun-gold collar accents",
        "gk_primary": "#16A34A", "gk_secondary": "#14532D",
        "played": 11, "won": 2, "drawn": 6, "lost": 3, "gf": 9, "ga": 11, "pts": 12, "fdr_rating": 2,
    },
    {
        "id": "mokawloon", "fotmob_id": 101757, "name_en": "Al Mokawloon Al Arab", "name_ar": "المقاولون العرب", "short_en": "MOK",
        "city_en": "Cairo", "city_ar": "القاهرة", "stadium_en": "Arab Contractors Stadium", "stadium_ar": "ستاد المقاولون العرب",
        "primary_color": "#EAB308", "secondary_color": "#18181B", "accent_color": "#CA8A04", "text_on_primary": "#18181B",
        "kit_manufacturer": "Umbro", "kit_pattern": "stripes",
        "kit_description": "2026/27 Mountain Wolves Gold & Black stripes",
        "gk_primary": "#2563EB", "gk_secondary": "#1E3A8A",
        "played": 11, "won": 2, "drawn": 5, "lost": 4, "gf": 8, "ga": 12, "pts": 11, "fdr_rating": 2,
    },
    {
        "id": "ghazl", "fotmob_id": 101752, "name_en": "Ghazl El Mahalla", "name_ar": "غزل المحلة", "short_en": "GHA",
        "city_en": "El Mahalla", "city_ar": "المحلة الكبرى", "stadium_en": "Ghazl El Mahalla Stadium", "stadium_ar": "ستاد غزل المحلة",
        "primary_color": "#38BDF8", "secondary_color": "#0F172A", "accent_color": "#0284C7", "text_on_primary": "#0F172A",
        "kit_manufacturer": "Joma", "kit_pattern": "chest_band",
        "kit_description": "2026/27 Delta Sky Blue with midnight navy chest band",
        "gk_primary": "#DC2626", "gk_secondary": "#7F1D1D",
        "played": 11, "won": 2, "drawn": 4, "lost": 5, "gf": 8, "ga": 14, "pts": 10, "fdr_rating": 2,
    },
    {
        "id": "petrojet", "fotmob_id": 103017, "name_en": "Petrojet", "name_ar": "بتروجيت", "short_en": "PET",
        "city_en": "Suez", "city_ar": "السويس", "stadium_en": "Petrosport Stadium", "stadium_ar": "ملعب بتروسبورت",
        "primary_color": "#2563EB", "secondary_color": "#EF4444", "accent_color": "#1D4ED8", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Tempo", "kit_pattern": "chest_band",
        "kit_description": "2026/27 Royal Blue with Suez Crimson horizontal band",
        "gk_primary": "#D97706", "gk_secondary": "#78350F",
        "played": 11, "won": 2, "drawn": 3, "lost": 6, "gf": 10, "ga": 19, "pts": 9, "fdr_rating": 1,
    },
    {
        "id": "elqanah", "fotmob_id": 316488, "name_en": "El Qanah", "name_ar": "القناة", "short_en": "QAN",
        "city_en": "Ismailia", "city_ar": "الإسماعيلية", "stadium_en": "Suez Canal Stadium", "stadium_ar": "ستاد هيئة قناة السويس",
        "primary_color": "#0EA5E9", "secondary_color": "#FFFFFF", "accent_color": "#0369A1", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Diadora", "kit_pattern": "hoops",
        "kit_description": "2026/27 Ismailia Canal Blue & crisp white hoops",
        "gk_primary": "#9333EA", "gk_secondary": "#581C87",
        "played": 11, "won": 1, "drawn": 5, "lost": 5, "gf": 6, "ga": 13, "pts": 8, "fdr_rating": 1,
    },
    {
        "id": "asyut", "fotmob_id": 139526, "name_en": "Asyut Petroleum", "name_ar": "بترول أسيوط", "short_en": "ASY",
        "city_en": "Asyut", "city_ar": "أسيوط", "stadium_en": "Asyut Petroleum Stadium", "stadium_ar": "ستاد بترول أسيوط",
        "primary_color": "#4338CA", "secondary_color": "#F97316", "accent_color": "#312E81", "text_on_primary": "#FFFFFF",
        "kit_manufacturer": "Tempo", "kit_pattern": "sash",
        "kit_description": "2026/27 Upper Egypt Indigo with vibrant orange sash",
        "gk_primary": "#22C55E", "gk_secondary": "#14532D",
        "played": 11, "won": 1, "drawn": 3, "lost": 7, "gf": 6, "ga": 19, "pts": 6, "fdr_rating": 1,
    },
]

# Real 2026/27 players per club: (name, short_name, pos, price, form, total_pts, gw_pts, ownership, goals, assists, cs, shirt)
PLAYERS_BY_CLUB: Dict[str, List[tuple]] = {
    "alahly": [
        ("Mohamed El Shenawy", "El Shenawy", "GKP", 6.0, 6.4, 52, 6, 38.2, 0, 0, 6, 1),
        ("Mostafa Shobeir", "Shobeir", "GKP", 5.0, 4.8, 28, 0, 6.4, 0, 0, 3, 31),
        ("Mohamed Hany", "M. Hany", "DEF", 5.8, 6.2, 54, 7, 24.5, 1, 3, 6, 30),
        ("Yasser Ibrahim", "Y. Ibrahim", "DEF", 5.5, 5.9, 49, 6, 16.8, 1, 0, 6, 6),
        ("Achraf Dari", "A. Dari", "DEF", 5.6, 5.7, 46, 5, 12.1, 1, 1, 5, 15),
        ("Karim El Debes", "El Debes", "DEF", 5.2, 5.5, 42, 6, 9.7, 0, 3, 5, 29),
        ("Emam Ashour", "E. Ashour", "MID", 11.5, 8.6, 84, 14, 54.3, 6, 5, 5, 22),
        ("Ahmed Sayed Zizo", "Zizo", "MID", 12.5, 8.9, 88, 13, 61.2, 7, 6, 5, 25),
        ("Marwan Attia", "M. Attia", "MID", 6.2, 5.8, 46, 4, 14.0, 1, 2, 5, 13),
        ("Achraf Bencharki", "Bencharki", "MID", 9.0, 7.1, 63, 9, 22.8, 4, 4, 4, 17),
        ("Hussein El Shahat", "El Shahat", "MID", 8.5, 6.7, 58, 7, 19.4, 4, 3, 5, 14),
        ("Mounsef Bakrar", "Bakrar", "FWD", 9.8, 7.4, 66, 11, 27.6, 7, 2, 0, 9),
        ("Soufiane Benjdida", "Benjdida", "FWD", 8.0, 6.1, 47, 5, 11.3, 4, 2, 0, 19),
    ],
    "pyramids": [
        ("Ahmed El Shenawy", "A. Shenawy", "GKP", 6.2, 7.3, 64, 7, 41.0, 0, 0, 8, 1),
        ("Mahmoud Gad", "M. Gad", "GKP", 4.8, 4.2, 18, 0, 4.1, 0, 0, 2, 99),
        ("Mohamed Chibi", "M. Chibi", "DEF", 6.5, 7.8, 74, 11, 47.9, 2, 6, 8, 15),
        ("Ahmed Samy", "A. Samy", "DEF", 5.8, 6.9, 62, 6, 29.3, 2, 0, 8, 4),
        ("Mahmoud Marei", "M. Marei", "DEF", 5.6, 6.5, 58, 6, 18.2, 1, 1, 8, 5),
        ("Mohamed Hamdi", "M. Hamdi", "DEF", 5.9, 6.8, 61, 8, 24.4, 1, 3, 7, 21),
        ("Nasser Maher", "N. Maher", "MID", 8.8, 7.6, 71, 10, 31.2, 5, 5, 6, 10),
        ("Walid El Karti", "El Karti", "MID", 7.8, 6.9, 61, 6, 17.5, 3, 4, 7, 18),
        ("Mohanad Lasheen", "Lasheen", "MID", 6.3, 6.1, 51, 5, 11.9, 1, 3, 7, 14),
        ("Mostafa Fathi", "M. Fathi", "MID", 9.5, 8.2, 79, 12, 39.7, 6, 5, 6, 11),
        ("Mostafa Zico", "M. Zico", "MID", 7.2, 6.6, 57, 7, 15.8, 4, 3, 5, 30),
        ("Fiston Mayele", "Mayele", "FWD", 11.8, 8.7, 86, 13, 52.1, 9, 2, 0, 9),
        ("Nadhir Benbouali", "Benbouali", "FWD", 8.2, 6.4, 50, 6, 10.6, 5, 1, 0, 19),
    ],
    "zamalek": [
        ("Mohamed Sobhi", "M. Sobhi", "GKP", 5.5, 6.1, 50, 2, 22.8, 0, 0, 5, 16),
        ("Mohamed Awad", "M. Awad", "GKP", 5.2, 4.9, 31, 0, 8.3, 0, 0, 3, 1),
        ("Ahmed Fatouh", "Fatouh", "DEF", 6.0, 6.6, 57, 5, 33.4, 1, 4, 5, 13),
        ("Omar Gaber", "O. Gaber", "DEF", 5.5, 5.9, 49, 2, 18.7, 0, 3, 5, 4),
        ("Mahmoud El Wensh", "El Wensh", "DEF", 5.7, 6.2, 52, 2, 21.0, 2, 0, 5, 28),
        ("Mahmoud Bentayg", "Bentayg", "DEF", 5.4, 5.8, 46, 3, 14.2, 1, 2, 4, 3),
        ("Abdallah El Said", "El Said", "MID", 8.8, 7.3, 67, 5, 29.8, 4, 6, 4, 19),
        ("Mohamed Shehata", "M. Shehata", "MID", 6.4, 6.0, 48, 3, 13.5, 2, 2, 4, 22),
        ("Chico Banza", "C. Banza", "MID", 7.8, 6.8, 59, 4, 16.4, 4, 3, 3, 7),
        ("Seif Gaafar", "S. Gaafar", "MID", 6.0, 5.4, 41, 2, 7.9, 2, 2, 4, 12),
        ("Oday Dabbagh", "Dabbagh", "FWD", 9.5, 7.5, 68, 6, 31.0, 7, 2, 0, 9),
        ("Nasser Mansi", "N. Mansi", "FWD", 8.2, 6.5, 54, 2, 17.6, 6, 1, 0, 9),
        ("Ahmed Sherif", "A. Sherif", "FWD", 6.8, 5.7, 42, 2, 8.5, 4, 1, 0, 17),
    ],
    "zed": [
        ("Aly Lotfi", "A. Lotfi", "GKP", 5.2, 6.0, 49, 2, 14.2, 0, 0, 5, 1),
        ("Amr Hossam", "A. Hossam", "GKP", 4.3, 3.8, 12, 0, 2.1, 0, 0, 1, 23),
        ("Abdallah Bakri", "A. Bakri", "DEF", 5.0, 5.7, 45, 5, 11.4, 1, 1, 5, 5),
        ("Mohamed Rabia", "M. Rabia", "DEF", 4.9, 5.6, 44, 6, 9.8, 1, 0, 5, 4),
        ("Ali Gamal", "A. Gamal", "DEF", 4.8, 5.3, 40, 4, 7.2, 0, 2, 4, 2),
        ("Ahmed Tarek", "A. Tarek", "DEF", 4.6, 5.0, 36, 2, 5.4, 0, 1, 4, 24),
        ("Mostafa Saad Messi", "M. Saad", "MID", 7.4, 7.2, 64, 11, 23.6, 5, 4, 4, 11),
        ("Ahmed Adel Messi", "Adel Messi", "MID", 6.8, 6.5, 55, 8, 14.9, 3, 5, 4, 10),
        ("Abdelrahman El Banouby", "El Banouby", "MID", 6.2, 6.1, 49, 7, 10.3, 3, 3, 4, 8),
        ("Peter Zilu Mutumosi", "Mutumosi", "MID", 5.5, 5.3, 39, 3, 4.7, 1, 2, 4, 6),
        ("Shady Hussein", "S. Hussein", "FWD", 7.8, 7.0, 61, 12, 20.4, 6, 2, 0, 9),
        ("Dilson", "Dilson", "FWD", 6.7, 5.8, 44, 6, 6.8, 4, 2, 0, 19),
        ("Raafat Khalil", "R. Khalil", "MID", 5.6, 5.4, 38, 5, 5.9, 2, 2, 3, 21),
    ],
    "ceramica": [
        ("Mohamed Bassam", "Bassam", "GKP", 5.3, 5.8, 46, 3, 15.6, 0, 0, 4, 1),
        ("Islam Hesham", "I. Hesham", "GKP", 4.2, 3.5, 8, 0, 1.4, 0, 0, 1, 16),
        ("Ragab Nabil", "R. Nabil", "DEF", 5.0, 5.5, 43, 2, 10.1, 1, 1, 4, 5),
        ("Ahmed Ramadan Beckham", "Beckham", "DEF", 5.2, 5.8, 46, 3, 14.5, 1, 2, 4, 6),
        ("Hussein El Sayed", "H. El Sayed", "DEF", 5.1, 5.7, 45, 5, 11.2, 1, 3, 4, 21),
        ("Abdelrahman Bodi", "Bodi", "DEF", 4.6, 4.9, 34, 2, 4.2, 0, 1, 3, 3),
        ("Ahmed Belhadji", "Belhadji", "MID", 8.2, 7.4, 66, 8, 25.1, 5, 5, 4, 10),
        ("Sodiq Awujoola", "Awujoola", "MID", 7.5, 6.9, 59, 6, 18.8, 4, 4, 3, 7),
        ("Amr El Soleya", "El Soleya", "MID", 6.1, 5.6, 43, 3, 9.4, 2, 2, 4, 17),
        ("Karim Nedved", "Nedved", "MID", 5.8, 5.4, 40, 2, 6.2, 1, 2, 4, 14),
        ("Fagrie Lakay", "Lakay", "FWD", 7.9, 6.6, 55, 6, 15.3, 5, 3, 0, 9),
        ("Nejc Gradisar", "Gradisar", "FWD", 7.4, 6.2, 49, 4, 10.7, 5, 1, 0, 11),
        ("Marwan Osman", "M. Osman", "FWD", 5.9, 5.1, 33, 2, 3.8, 3, 0, 0, 29),
    ],
    "almasry": [
        ("Mahmoud Gad El Mawla", "El Mawla", "GKP", 5.0, 5.7, 45, 2, 11.8, 0, 0, 4, 1),
        ("Essam Tharwat", "Tharwat", "GKP", 4.3, 3.9, 14, 0, 2.0, 0, 0, 1, 16),
        ("Baher El Mohamady", "El Mohamady", "DEF", 5.2, 5.9, 47, 5, 16.3, 2, 1, 4, 4),
        ("Karim El Eraky", "El Eraky", "DEF", 5.0, 5.6, 44, 4, 12.1, 0, 3, 4, 2),
        ("Khaled Sobhi", "K. Sobhi", "DEF", 4.9, 5.4, 41, 2, 8.7, 1, 0, 4, 5),
        ("Amr Saadawy", "Saadawy", "DEF", 4.8, 5.2, 39, 2, 6.9, 0, 2, 4, 13),
        ("Mahmoud Hamada", "M. Hamada", "MID", 6.2, 5.9, 46, 3, 12.4, 2, 2, 4, 8),
        ("Abderrahim Deghmoum", "Deghmoum", "MID", 7.3, 6.8, 57, 7, 17.2, 4, 4, 3, 10),
        ("Hassan Ali", "H. Ali", "MID", 6.0, 5.7, 44, 4, 9.1, 2, 3, 4, 14),
        ("Moustafa Zeidan", "Zeidan", "MID", 6.6, 6.1, 48, 5, 10.8, 3, 3, 3, 20),
        ("Salah Mohsen", "S. Mohsen", "FWD", 8.0, 7.1, 61, 8, 22.9, 6, 2, 0, 9),
        ("Mohamed El Shami", "El Shami", "FWD", 7.1, 6.3, 50, 5, 13.7, 4, 3, 0, 11),
        ("Fakhreddine Ben Youssef", "Ben Youssef", "FWD", 6.5, 5.5, 38, 2, 5.4, 3, 1, 0, 19),
    ],
    "smouha": [
        ("Ahmed Mayhoub", "Mayhoub", "GKP", 4.9, 6.1, 51, 9, 13.4, 0, 0, 5, 1),
        ("El Hany Soliman", "H. Soliman", "GKP", 4.4, 4.1, 16, 0, 2.9, 0, 0, 2, 16),
        ("Mohamed Desouki", "Desouki", "DEF", 4.8, 5.6, 44, 6, 9.5, 1, 2, 5, 3),
        ("Barakat Haggag", "Haggag", "DEF", 4.7, 5.4, 42, 6, 7.8, 1, 1, 5, 6),
        ("Sherif Reda", "S. Reda", "DEF", 4.6, 5.2, 39, 5, 6.2, 0, 2, 4, 2),
        ("Medhat Fakhousa", "Fakhousa", "DEF", 4.5, 4.8, 34, 4, 4.1, 0, 1, 4, 24),
        ("Ahmed El Nadry", "El Nadry", "MID", 5.8, 5.7, 45, 5, 8.8, 2, 2, 4, 8),
        ("Samir Fekri", "S. Fekri", "MID", 6.5, 6.4, 53, 8, 14.3, 4, 3, 4, 10),
        ("Dodo Dokou", "Dokou", "MID", 5.6, 5.5, 41, 4, 6.6, 1, 3, 4, 14),
        ("Abdelkabir El Ouadi", "El Ouadi", "MID", 6.1, 5.9, 46, 5, 9.2, 3, 2, 3, 11),
        ("Marwan Hamdi", "Marwan Hamdi", "FWD", 7.3, 6.7, 56, 8, 16.7, 5, 2, 0, 9),
        ("Pape Badji", "P. Badji", "FWD", 6.6, 6.1, 47, 7, 10.4, 5, 1, 0, 18),
        ("Hossam Hassan Jr", "H. Hassan", "FWD", 5.9, 5.2, 35, 3, 4.5, 3, 1, 0, 27),
    ],
    "ittihad": [
        ("Sobhy Soliman", "S. Soliman", "GKP", 4.8, 5.9, 48, 7, 10.6, 0, 0, 4, 1),
        ("El Mahdi Soliman", "M. Soliman", "GKP", 4.5, 4.3, 19, 0, 3.2, 0, 0, 2, 16),
        ("Mostafa Ibrahim", "M. Ibrahim", "DEF", 4.8, 5.8, 46, 7, 11.2, 2, 0, 4, 5),
        ("Karim El Deeb", "El Deeb", "DEF", 4.7, 5.5, 43, 6, 8.9, 0, 3, 4, 3),
        ("Hisham Salah", "H. Salah", "DEF", 4.6, 5.3, 40, 6, 7.1, 0, 2, 4, 2),
        ("Seif Teka", "S. Teka", "DEF", 4.5, 4.9, 35, 5, 4.8, 1, 0, 3, 4),
        ("Mahmoud Donga", "Donga", "MID", 5.7, 5.6, 43, 4, 9.6, 1, 2, 4, 6),
        ("Mohamed Fakhry", "M. Fakhry", "MID", 5.9, 5.8, 45, 6, 8.4, 2, 3, 4, 8),
        ("Nasser Nasser", "N. Nasser", "MID", 5.4, 5.3, 39, 3, 5.1, 2, 1, 4, 14),
        ("Benjamin Boateng", "Boateng", "MID", 6.4, 6.3, 51, 8, 11.9, 4, 2, 3, 11),
        ("Hossam Hassan", "Hossam Hassan", "FWD", 7.4, 6.8, 58, 9, 19.3, 6, 2, 0, 9),
        ("Fady Farid", "F. Farid", "FWD", 6.2, 5.5, 41, 5, 6.7, 4, 1, 0, 19),
        ("Emmanuel Apeh", "Apeh", "FWD", 5.8, 5.1, 34, 2, 3.9, 3, 1, 0, 20),
    ],
    "nbe": [
        ("Abdelaziz El Balouti", "El Balouti", "GKP", 4.8, 5.5, 43, 2, 9.2, 0, 0, 4, 1),
        ("Ahmed Sobhi", "A. Sobhi", "GKP", 4.3, 3.7, 11, 0, 1.8, 0, 0, 1, 16),
        ("Mahmoud El Gazar", "El Gazar", "DEF", 4.7, 5.3, 40, 2, 7.4, 1, 0, 4, 5),
        ("Ahmed Meteb", "Meteb", "DEF", 4.6, 5.1, 38, 2, 5.6, 0, 2, 4, 2),
        ("Hatem Sukar", "Sukar", "DEF", 4.6, 5.2, 39, 2, 6.3, 0, 2, 4, 3),
        ("Alpha Boubacar Keita", "Keita", "DEF", 4.5, 4.9, 35, 1, 4.0, 1, 0, 3, 24),
        ("Mostafa Shalaby", "M. Shalaby", "MID", 7.0, 6.4, 52, 3, 14.1, 4, 3, 3, 11),
        ("Ahmed Madbouli", "Madbouli", "MID", 6.2, 5.9, 46, 2, 8.8, 2, 4, 3, 10),
        ("Sayed Abdallah Sika", "Sika", "MID", 5.9, 5.6, 42, 2, 6.5, 2, 2, 3, 14),
        ("Mohamed Fathi", "M. Fathi", "MID", 5.2, 5.0, 35, 2, 3.7, 1, 1, 4, 8),
        ("Osama Faisal", "O. Faisal", "FWD", 7.6, 6.9, 59, 2, 21.4, 6, 2, 0, 9),
        ("Ahmed Yasser Rayan", "Rayan", "FWD", 7.2, 6.3, 50, 2, 13.9, 5, 1, 0, 18),
        ("Yaw Annor", "Annor", "FWD", 6.4, 5.7, 43, 2, 7.2, 3, 3, 0, 7),
    ],
    "enppi": [
        ("Abdel Rahman Samir", "A. Samir", "GKP", 4.7, 5.6, 44, 5, 8.5, 0, 0, 4, 1),
        ("Reda El Sayed", "R. El Sayed", "GKP", 4.2, 3.6, 10, 0, 1.5, 0, 0, 1, 23),
        ("Ahmed Kalosha", "Kalosha", "DEF", 4.7, 5.5, 43, 5, 9.8, 2, 0, 4, 4),
        ("Marwan Dawoud", "Dawoud", "DEF", 4.6, 5.2, 39, 4, 6.4, 0, 2, 4, 13),
        ("Mohamed Samir", "M. Samir", "DEF", 4.5, 5.0, 36, 3, 4.9, 1, 0, 3, 5),
        ("Seif Elkhashab", "Elkhashab", "DEF", 4.4, 4.8, 33, 2, 3.5, 0, 1, 3, 2),
        ("Ziad Kamal", "Z. Kamal", "MID", 5.7, 5.8, 45, 5, 8.9, 2, 3, 3, 6),
        ("Ahmed Hawash", "Hawash", "MID", 6.0, 6.1, 49, 6, 11.2, 3, 3, 3, 10),
        ("Ammar Hamdi", "Ammar", "MID", 5.8, 5.6, 42, 4, 7.5, 2, 2, 3, 14),
        ("Ahmed El Agouz", "El Agouz", "MID", 5.2, 5.1, 36, 3, 4.2, 1, 2, 3, 8),
        ("Hossam Ghanem", "Ghanem", "FWD", 6.3, 5.9, 46, 6, 9.1, 4, 2, 0, 9),
        ("Ousseynou Bodian", "Bodian", "FWD", 6.0, 5.5, 40, 4, 5.8, 4, 1, 0, 19),
        ("Ali Ehab", "A. Ehab", "FWD", 5.4, 4.9, 31, 2, 2.7, 2, 1, 0, 27),
    ],
    "wadidegla": [
        ("Amr Hossam", "A. Hossam", "GKP", 4.6, 5.3, 40, 3, 6.4, 0, 0, 4, 1),
        ("Ziad Seyam", "Seyam", "GKP", 4.1, 3.4, 8, 0, 1.1, 0, 0, 1, 16),
        ("Mahmoud Diasty", "Diasty", "DEF", 4.5, 5.1, 37, 3, 5.2, 1, 1, 4, 5),
        ("Omar Adly", "O. Adly", "DEF", 4.4, 4.9, 35, 2, 4.3, 0, 2, 4, 3),
        ("Ahmed Abdin", "Abdin", "DEF", 4.4, 4.8, 33, 2, 3.8, 0, 1, 3, 4),
        ("Ragab El Safi", "El Safi", "DEF", 4.3, 4.6, 30, 2, 2.9, 0, 1, 3, 2),
        ("Youssef Oya", "Oya", "MID", 5.8, 5.9, 46, 6, 8.3, 3, 3, 3, 10),
        ("Hamza Hassan", "H. Hassan", "MID", 5.4, 5.4, 40, 4, 5.5, 2, 2, 3, 8),
        ("Ahmed Atef", "A. Atef", "MID", 5.2, 5.1, 36, 3, 4.1, 1, 2, 3, 14),
        ("Kareem El Banna", "El Banna", "MID", 4.9, 4.8, 32, 2, 2.8, 1, 1, 3, 17),
        ("Mohamed Helal", "M. Helal", "FWD", 6.4, 6.0, 48, 7, 10.2, 5, 2, 0, 9),
        ("Ali Hussein", "A. Hussein", "FWD", 5.8, 5.3, 38, 3, 4.6, 3, 2, 0, 11),
        ("Ibrahim El Bahrawy", "El Bahrawy", "FWD", 5.3, 4.7, 29, 2, 2.1, 2, 1, 0, 19),
    ],
    "modernsport": [
        ("Mostafa Makhlouf", "Makhlouf", "GKP", 4.6, 5.4, 41, 3, 7.1, 0, 0, 4, 1),
        ("Mohamed Magdy", "M. Magdy", "GKP", 4.1, 3.5, 9, 0, 1.3, 0, 0, 1, 16),
        ("Ali Fawzi", "A. Fawzi", "DEF", 4.6, 5.3, 40, 3, 6.8, 1, 2, 4, 2),
        ("Mahmoud Shaaban", "M. Shaaban", "DEF", 4.5, 5.0, 36, 2, 4.9, 0, 1, 4, 4),
        ("Mahmoud El Halawani", "El Halawani", "DEF", 4.4, 4.8, 33, 2, 3.6, 1, 0, 3, 5),
        ("Tarek Taha", "T. Taha", "DEF", 4.4, 4.7, 31, 2, 3.1, 0, 1, 3, 3),
        ("Ghanam Mohamed", "Ghanam", "MID", 5.8, 5.8, 44, 4, 8.2, 2, 2, 3, 8),
        ("Ahmed Youssef", "A. Youssef", "MID", 5.5, 5.4, 40, 3, 5.7, 2, 2, 3, 14),
        ("Mohamed Mosaad", "Mosaad", "MID", 5.3, 5.2, 37, 3, 4.4, 1, 2, 3, 10),
        ("Mostafa Ashraf", "M. Ashraf", "MID", 5.0, 4.9, 33, 2, 3.2, 1, 1, 3, 22),
        ("Mahmoud Mamdouh", "Mamdouh", "FWD", 6.2, 5.7, 43, 4, 7.9, 4, 2, 0, 9),
        ("Arnold Eba", "A. Eba", "FWD", 6.0, 5.5, 40, 3, 6.1, 4, 1, 0, 19),
        ("Ahmed Mostafa", "A. Mostafa", "FWD", 5.6, 5.0, 34, 2, 3.5, 2, 2, 0, 11),
    ],
    "abugir": [
        ("Mahmoud Genesh", "Genesh", "GKP", 4.5, 5.4, 41, 3, 6.9, 0, 0, 3, 1),
        ("Mohamed Shika", "Shika", "GKP", 4.0, 3.4, 8, 0, 1.2, 0, 0, 1, 16),
        ("Mohamed Dabash", "Dabash", "DEF", 4.5, 5.2, 38, 3, 5.4, 1, 1, 3, 5),
        ("Ahmed Fayez", "Fayez", "DEF", 4.4, 5.0, 35, 3, 4.1, 0, 2, 3, 3),
        ("Mohamed Alaa", "M. Alaa", "DEF", 4.3, 4.7, 31, 2, 3.0, 0, 1, 3, 4),
        ("Islam Ashraf", "I. Ashraf", "DEF", 4.2, 4.6, 29, 2, 2.4, 0, 1, 2, 2),
        ("Emad Hamdi", "E. Hamdi", "MID", 5.4, 5.5, 41, 4, 5.8, 2, 2, 3, 8),
        ("Glid Otanga", "Otanga", "MID", 5.5, 5.6, 42, 4, 6.1, 2, 3, 2, 10),
        ("Gaber Kamel", "G. Kamel", "MID", 5.0, 4.9, 34, 2, 3.3, 1, 2, 3, 6),
        ("Emad Fathi", "E. Fathi", "MID", 5.1, 5.1, 36, 3, 3.9, 2, 1, 2, 14),
        ("Favour Akem", "Akem", "FWD", 6.1, 5.9, 45, 6, 8.7, 5, 1, 0, 9),
        ("Ziad Farag", "Z. Farag", "FWD", 5.6, 5.3, 37, 3, 4.4, 3, 2, 0, 11),
        ("Mostafa Shehata", "M. Shehata", "FWD", 5.2, 4.8, 30, 2, 2.5, 2, 1, 0, 19),
    ],
    "talaea": [
        ("Omar Radwan", "Radwan", "GKP", 4.5, 5.2, 39, 3, 5.9, 0, 0, 3, 1),
        ("Emad El Sayed", "E. El Sayed", "GKP", 4.1, 3.6, 10, 0, 1.4, 0, 0, 1, 16),
        ("Khaled Stouhi", "Stouhi", "DEF", 4.5, 5.1, 37, 3, 5.3, 1, 0, 3, 5),
        ("Ahmed Zola", "Zola", "DEF", 4.5, 5.2, 38, 3, 5.8, 1, 2, 3, 2),
        ("Mohamed Fathallah", "Fathallah", "DEF", 4.4, 4.8, 33, 2, 3.7, 0, 1, 3, 4),
        ("Mahmoud Shabana", "Shabana", "DEF", 4.4, 4.9, 34, 2, 4.0, 1, 0, 3, 6),
        ("Islam Mohareb", "Mohareb", "MID", 5.6, 5.5, 42, 4, 6.7, 2, 3, 3, 10),
        ("Ali Hamdi", "A. Hamdi", "MID", 5.2, 5.1, 36, 3, 4.2, 1, 2, 3, 8),
        ("Karim Tarek", "K. Tarek", "MID", 5.5, 5.4, 40, 3, 5.4, 3, 1, 2, 11),
        ("Mostafa El Khawaga", "El Khawaga", "MID", 5.0, 4.8, 32, 2, 2.9, 1, 1, 3, 14),
        ("Godwin Chika", "G. Chika", "FWD", 6.0, 5.7, 43, 4, 7.6, 4, 2, 0, 9),
        ("Ahmed Samir", "A. Samir", "FWD", 5.8, 5.4, 39, 3, 5.1, 3, 2, 0, 7),
        ("Youssef Wahid", "Wahid", "FWD", 5.1, 4.6, 28, 2, 2.0, 2, 0, 0, 19),
    ],
    "elgouna": [
        ("Ahmed Masoud", "Masoud", "GKP", 4.5, 5.3, 40, 3, 6.2, 0, 0, 3, 1),
        ("Ziad Askar", "Askar", "GKP", 4.0, 3.3, 7, 0, 1.0, 0, 0, 1, 16),
        ("Ahmed Shousha", "Shousha", "DEF", 4.5, 5.2, 38, 3, 5.7, 1, 1, 3, 5),
        ("Ahmed Abdelrasoul", "Abdelrasoul", "DEF", 4.4, 4.9, 34, 2, 3.9, 0, 1, 3, 4),
        ("Alieu Jatta", "Jatta", "DEF", 4.4, 4.8, 33, 2, 3.4, 0, 1, 3, 2),
        ("Mohamed El Daghimi", "El Daghimi", "DEF", 4.3, 4.6, 30, 2, 2.6, 0, 1, 3, 3),
        ("Khaled Ahmed", "K. Ahmed", "MID", 5.6, 5.7, 43, 5, 7.1, 3, 2, 3, 10),
        ("Nour El Sayed", "N. El Sayed", "MID", 5.1, 5.0, 35, 3, 3.8, 1, 2, 3, 8),
        ("Michael Egbemba", "Egbemba", "MID", 5.4, 5.3, 39, 4, 4.9, 2, 2, 2, 14),
        ("Ahmed Gamal", "A. Gamal", "MID", 5.0, 4.9, 33, 2, 3.1, 1, 1, 3, 17),
        ("Tolulope Ojo", "Ojo", "FWD", 5.9, 5.6, 42, 5, 6.8, 4, 1, 0, 9),
        ("Ahmed Zaki", "A. Zaki", "FWD", 5.5, 5.1, 35, 2, 3.7, 3, 1, 0, 11),
        ("Mohamed Reda", "M. Reda", "FWD", 5.2, 4.8, 30, 2, 2.4, 2, 1, 0, 19),
    ],
    "mokawloon": [
        ("Mahmoud Abou El Soud", "Abou El Soud", "GKP", 4.5, 5.0, 36, 2, 5.3, 0, 0, 3, 1),
        ("Amer Amer", "Amer", "GKP", 4.1, 3.5, 9, 0, 1.3, 0, 0, 1, 16),
        ("Farouk Noureddine", "Noureddine", "DEF", 4.4, 4.9, 34, 2, 4.1, 1, 0, 3, 5),
        ("Louay Wael", "L. Wael", "DEF", 4.4, 4.8, 33, 2, 3.6, 0, 1, 3, 4),
        ("Joseph Ochaya", "Ochaya", "DEF", 4.6, 5.2, 38, 3, 6.0, 1, 2, 3, 3),
        ("Amir Abed", "A. Abed", "DEF", 4.3, 4.6, 30, 2, 2.7, 0, 1, 2, 2),
        ("Mohamed Magli", "Magli", "MID", 5.3, 5.2, 37, 3, 4.5, 2, 2, 2, 8),
        ("Abdelrahman Khaled Gebna", "Gebna", "MID", 5.5, 5.4, 39, 3, 5.2, 2, 2, 2, 10),
        ("Omar Saviola", "Saviola", "MID", 5.1, 4.9, 33, 2, 3.0, 1, 2, 2, 14),
        ("Ahmed El Shimi", "El Shimi", "MID", 4.9, 4.7, 30, 2, 2.4, 1, 1, 2, 6),
        ("Idrissa Thiam", "Thiam", "FWD", 6.2, 6.0, 47, 5, 8.9, 5, 2, 0, 9),
        ("Mohamed Salem", "M. Salem", "FWD", 5.6, 5.1, 35, 2, 3.8, 3, 1, 0, 11),
        ("Joachim Ojera", "Ojera", "FWD", 5.3, 4.8, 31, 2, 2.5, 2, 1, 0, 19),
    ],
    "ghazl": [
        ("Ahmed El Arabi", "El Arabi", "GKP", 4.4, 4.9, 34, 2, 4.7, 0, 0, 2, 1),
        ("Ahmed El Nafarawy", "El Nafarawy", "GKP", 4.0, 3.2, 6, 0, 0.9, 0, 0, 1, 23),
        ("Yehia Zakaria", "Zakaria", "DEF", 4.4, 5.0, 35, 2, 5.1, 0, 2, 2, 3),
        ("Ahmed El Aash", "El Aash", "DEF", 4.3, 4.7, 31, 2, 3.2, 1, 0, 2, 5),
        ("Mohamed Abdelghani", "Abdelghani", "DEF", 4.5, 4.9, 34, 2, 4.6, 1, 0, 2, 4),
        ("Fares Nechat Djabri", "Djabri", "DEF", 4.3, 4.6, 29, 1, 2.5, 0, 1, 2, 2),
        ("Mory Toure", "M. Toure", "MID", 5.2, 5.1, 36, 2, 4.1, 1, 2, 2, 6),
        ("Rached Arfaoui", "Arfaoui", "MID", 5.6, 5.5, 41, 4, 6.3, 3, 2, 2, 10),
        ("Mahmoud Salah", "M. Salah", "MID", 5.3, 5.2, 37, 3, 4.8, 2, 2, 2, 11),
        ("Ahmed Osman", "A. Osman", "MID", 4.9, 4.7, 30, 2, 2.3, 1, 1, 2, 8),
        ("Abdo Yehia", "Abdo Yehia", "FWD", 5.9, 5.6, 43, 5, 7.8, 4, 2, 0, 9),
        ("Amr Gomaa", "Gomaa", "FWD", 5.4, 5.0, 34, 2, 3.4, 3, 1, 0, 19),
        ("Abdelfattah Sheta", "Sheta", "FWD", 5.1, 4.7, 29, 2, 2.1, 2, 1, 0, 17),
    ],
    "petrojet": [
        ("Omar Salah", "O. Salah", "GKP", 4.3, 4.5, 29, 2, 3.9, 0, 0, 2, 1),
        ("Mohamed Khalifa", "Khalifa", "GKP", 4.0, 3.1, 5, 0, 0.8, 0, 0, 0, 16),
        ("Ahmed Bahbah", "Bahbah", "DEF", 4.3, 4.6, 30, 2, 3.4, 1, 0, 2, 5),
        ("Mahmoud Shedid", "Shedid", "DEF", 4.3, 4.5, 28, 1, 2.9, 0, 1, 2, 3),
        ("Ahmed Yassin", "A. Yassin", "DEF", 4.2, 4.4, 26, 1, 2.2, 0, 0, 2, 4),
        ("Islam Abdullah", "I. Abdullah", "DEF", 4.2, 4.3, 25, 1, 1.9, 0, 1, 2, 2),
        ("Ahmed El Beblawy", "El Beblawy", "MID", 5.1, 5.0, 35, 3, 4.0, 2, 2, 2, 8),
        ("Faiz Ahmed", "Faiz", "MID", 5.2, 5.1, 36, 3, 4.3, 2, 2, 2, 10),
        ("Hamed Hamdan", "Hamdan", "MID", 4.9, 4.7, 31, 2, 2.6, 1, 1, 2, 6),
        ("Kareem El Deeb Jr", "K. El Deeb", "MID", 4.8, 4.6, 29, 2, 2.1, 1, 1, 2, 14),
        ("Mostafa El Badry", "El Badry", "FWD", 6.0, 5.8, 45, 7, 9.4, 5, 2, 0, 9),
        ("Gabriel Chukwudi", "Chukwudi", "FWD", 5.5, 5.1, 35, 4, 4.1, 3, 1, 0, 11),
        ("Badr Moussa", "Moussa", "FWD", 5.0, 4.5, 27, 2, 1.8, 2, 0, 0, 19),
    ],
    "elqanah": [
        ("Mostafa Mahmoud", "M. Mahmoud", "GKP", 4.2, 4.4, 28, 1, 3.2, 0, 0, 2, 1),
        ("Mohamed Shaaban", "Shaaban", "GKP", 4.0, 3.0, 5, 0, 0.7, 0, 0, 0, 16),
        ("Ali Elfil", "Elfil", "DEF", 4.2, 4.5, 28, 1, 2.8, 1, 0, 2, 5),
        ("Mahmoud Rizk", "Rizk", "DEF", 4.2, 4.4, 27, 1, 2.5, 0, 1, 2, 4),
        ("Ibrahim Samy", "I. Samy", "DEF", 4.1, 4.3, 25, 1, 2.0, 0, 0, 2, 2),
        ("Mohamed Hany Treka", "Treka", "DEF", 4.1, 4.2, 24, 1, 1.8, 0, 1, 2, 3),
        ("Momen Rady", "M. Rady", "MID", 5.0, 4.9, 34, 2, 3.6, 2, 1, 2, 10),
        ("Hossam Greisha", "Greisha", "MID", 5.1, 5.0, 35, 2, 4.0, 1, 3, 2, 7),
        ("Mohamed Sadek", "M. Sadek", "MID", 5.2, 5.1, 36, 2, 4.5, 2, 2, 2, 11),
        ("Mahmoud Hersha", "Hersha", "MID", 4.7, 4.5, 27, 2, 1.9, 1, 1, 2, 8),
        ("Hazem Abosena", "Abosena", "FWD", 5.4, 5.1, 35, 2, 4.3, 3, 1, 0, 9),
        ("Mawuli Wayo", "Wayo", "FWD", 5.3, 4.9, 33, 2, 3.4, 3, 0, 0, 19),
        ("Mody Shalata", "Shalata", "FWD", 4.9, 4.5, 26, 2, 1.6, 2, 0, 0, 18),
    ],
    "asyut": [
        ("Abdelrahman Medhat", "Medhat", "GKP", 4.1, 4.2, 25, 1, 2.6, 0, 0, 1, 1),
        ("Mohamed Sayed", "M. Sayed", "GKP", 4.0, 3.0, 4, 0, 0.6, 0, 0, 0, 16),
        ("Mahmoud Alaa", "M. Alaa", "DEF", 4.2, 4.3, 26, 1, 2.5, 1, 0, 1, 5),
        ("Ahmed Younes", "Younes", "DEF", 4.1, 4.1, 24, 1, 1.9, 0, 1, 1, 4),
        ("Ibrahim Abbas", "Abbas", "DEF", 4.0, 4.0, 22, 1, 1.6, 0, 0, 1, 2),
        ("Abdelrahman El Khamisi", "El Khamisi", "DEF", 4.0, 4.0, 21, 1, 1.4, 0, 1, 1, 3),
        ("Ziad Tarek", "Z. Tarek", "MID", 5.2, 5.0, 34, 4, 4.9, 2, 2, 1, 10),
        ("Mohamed Eid", "M. Eid", "MID", 4.8, 4.6, 28, 2, 2.2, 1, 1, 1, 8),
        ("Fathy Gamal", "F. Gamal", "MID", 4.7, 4.4, 26, 2, 1.8, 1, 1, 1, 6),
        ("Ahmed Khaled", "A. Khaled", "MID", 4.9, 4.7, 30, 2, 2.7, 1, 2, 1, 14),
        ("Joshua Egaji", "Egaji", "FWD", 5.4, 5.1, 34, 5, 4.2, 3, 1, 0, 9),
        ("Che Corines Bodne", "Bodne", "FWD", 5.1, 4.6, 27, 2, 1.9, 2, 1, 0, 11),
        ("Mohamed Hesha", "Hesha", "FWD", 4.8, 4.3, 23, 1, 1.3, 1, 1, 0, 19),
    ],
}

# Verified Rounds 10-13 + Full Rounds 14-16 for 5-GW FDR matrix (GW12-GW16)
FIXTURES_SEED = [
    # Round 10 (FT)
    ("r10-1", 10, "2026-12-08T17:00:00+02:00", "talaea", "wadidegla", "FT", 1, 1, "Gehaz El Reyada Stadium", "ستاد جهاز الرياضة", "ON Time Sports 1", 0),
    ("r10-2", 10, "2026-12-09T17:00:00+02:00", "modernsport", "elqanah", "FT", 0, 0, "Cairo International Stadium", "ستاد القاهرة الدولي", "ON Time Sports 2", 0),
    ("r10-3", 10, "2026-12-10T15:00:00+02:00", "abugir", "smouha", "FT", 1, 0, "Harras El Hodoud Stadium", "ستاد حرس الحدود", "ON Time Sports 2", 0),
    ("r10-4", 10, "2026-12-10T15:00:00+02:00", "asyut", "zed", "FT", 0, 2, "Asyut Petroleum Stadium", "ستاد بترول أسيوط", "ON Time Sports 1", 0),
    ("r10-5", 10, "2026-12-10T18:00:00+02:00", "ghazl", "alahly", "FT", 1, 2, "Ghazl El Mahalla Stadium", "ستاد غزل المحلة", "ON Time Sports 1", 1),
    ("r10-6", 10, "2026-12-10T20:00:00+02:00", "petrojet", "pyramids", "FT", 0, 2, "Petrosport Stadium", "ملعب بتروسبورت", "ON Time Sports 2", 0),

    # Round 11 (FT)
    ("r11-1", 11, "2026-12-14T15:00:00+02:00", "zed", "petrojet", "FT", 5, 2, "Cairo International Stadium", "ستاد القاهرة الدولي", "ON Time Sports 2", 0),
    ("r11-2", 11, "2026-12-14T17:00:00+02:00", "smouha", "zamalek", "FT", 1, 0, "Borg El Arab Stadium", "ستاد برج العرب", "ON Time Sports 1", 1),
    ("r11-3", 11, "2026-12-14T18:00:00+02:00", "pyramids", "nbe", "FT", 2, 0, "30 June Stadium", "ملعب 30 يونيو", "ON Time Sports 2", 0),
    ("r11-4", 11, "2026-12-14T20:00:00+02:00", "alahly", "asyut", "FT", 4, 1, "Cairo International Stadium", "ستاد القاهرة الدولي", "ON Time Sports 1", 1),
    ("r11-5", 11, "2026-12-15T15:00:00+02:00", "elgouna", "abugir", "FT", 1, 1, "Khaled Bichara Stadium", "ملعب خالد بشارة", "ON Time Sports 2", 0),
    ("r11-6", 11, "2026-12-15T17:00:00+02:00", "wadidegla", "ceramica", "FT", 1, 1, "Al Salam Stadium", "ستاد السلام", "ON Time Sports 1", 0),
    ("r11-7", 11, "2026-12-15T19:30:00+02:00", "elqanah", "ittihad", "FT", 0, 2, "Suez Canal Stadium", "ستاد هيئة قناة السويس", "ON Time Sports 2", 0),

    # Round 12 (Upcoming Dec 22-24, 2026)
    ("r12-1", 12, "2026-12-22T15:00:00+02:00", "asyut", "enppi", "UPCOMING", None, None, "Asyut Petroleum Stadium", "ستاد بترول أسيوط", "ON Time Sports 2", 0),
    ("r12-2", 12, "2026-12-22T15:00:00+02:00", "abugir", "wadidegla", "UPCOMING", None, None, "Harras El Hodoud Stadium", "ستاد حرس الحدود", "ON Time Sports 1", 0),
    ("r12-3", 12, "2026-12-22T18:00:00+02:00", "ghazl", "mokawloon", "UPCOMING", None, None, "Ghazl El Mahalla Stadium", "ستاد غزل المحلة", "ON Time Sports 1", 0),
    ("r12-4", 12, "2026-12-22T18:00:00+02:00", "nbe", "elqanah", "UPCOMING", None, None, "Cairo International Stadium", "ستاد القاهرة الدولي", "ON Time Sports 2", 0),
    ("r12-5", 12, "2026-12-23T15:00:00+02:00", "almasry", "elgouna", "UPCOMING", None, None, "Suez Canal Stadium", "ستاد هيئة قناة السويس", "ON Time Sports 2", 0),
    ("r12-6", 12, "2026-12-23T18:00:00+02:00", "zamalek", "talaea", "UPCOMING", None, None, "Cairo International Stadium", "ستاد القاهرة الدولي", "ON Time Sports 1", 1),
    ("r12-7", 12, "2026-12-23T18:00:00+02:00", "smouha", "pyramids", "UPCOMING", None, None, "Borg El Arab Stadium", "ستاد برج العرب", "ON Time Sports 2", 1),
    ("r12-8", 12, "2026-12-24T15:00:00+02:00", "ittihad", "zed", "UPCOMING", None, None, "Alexandria Stadium", "ستاد الإسكندرية", "ON Time Sports 1", 0),
    ("r12-9", 12, "2026-12-24T18:00:00+02:00", "ceramica", "alahly", "UPCOMING", None, None, "Arab Contractors Stadium", "ستاد المقاولون العرب", "ON Time Sports 1", 1),
    ("r12-10", 12, "2026-12-24T18:00:00+02:00", "petrojet", "modernsport", "UPCOMING", None, None, "Petrosport Stadium", "ملعب بتروسبورت", "ON Time Sports 2", 0),

    # Round 13 (Dec 27-29, 2026)
    ("r13-1", 13, "2026-12-27T15:00:00+02:00", "mokawloon", "abugir", "UPCOMING", None, None, "Arab Contractors Stadium", "ستاد المقاولون العرب", "ON Time Sports 2", 0),
    ("r13-2", 13, "2026-12-27T15:00:00+02:00", "elgouna", "ghazl", "UPCOMING", None, None, "Khaled Bichara Stadium", "ملعب خالد بشارة", "ON Time Sports 1", 0),
    ("r13-3", 13, "2026-12-27T18:00:00+02:00", "modernsport", "almasry", "UPCOMING", None, None, "Cairo International Stadium", "ستاد القاهرة الدولي", "ON Time Sports 1", 0),
    ("r13-4", 13, "2026-12-27T18:00:00+02:00", "enppi", "nbe", "UPCOMING", None, None, "Petrosport Stadium", "ملعب بتروسبورت", "ON Time Sports 2", 0),
    ("r13-5", 13, "2026-12-28T15:00:00+02:00", "zed", "smouha", "UPCOMING", None, None, "Cairo International Stadium", "ستاد القاهرة الدولي", "ON Time Sports 2", 0),
    ("r13-6", 13, "2026-12-28T19:00:00+02:00", "pyramids", "zamalek", "UPCOMING", None, None, "30 June Stadium", "ملعب 30 يونيو", "ON Time Sports 1", 1),
    ("r13-7", 13, "2026-12-29T15:00:00+02:00", "elqanah", "petrojet", "UPCOMING", None, None, "Suez Canal Stadium", "ستاد هيئة قناة السويس", "ON Time Sports 2", 0),
    ("r13-8", 13, "2026-12-29T17:30:00+02:00", "wadidegla", "asyut", "UPCOMING", None, None, "Al Salam Stadium", "ستاد السلام", "ON Time Sports 2", 0),
    ("r13-9", 13, "2026-12-29T19:30:00+02:00", "talaea", "ceramica", "UPCOMING", None, None, "Gehaz El Reyada Stadium", "ستاد جهاز الرياضة", "ON Time Sports 1", 0),
    ("r13-10", 13, "2026-12-29T20:00:00+02:00", "alahly", "ittihad", "UPCOMING", None, None, "Cairo International Stadium", "ستاد القاهرة الدولي", "ON Time Sports 1", 1),
]


def _extra_rounds_fixtures(club_map: Dict[str, Dict[str, Any]]) -> List[tuple]:
    # Deterministic balanced pairings for GW 14, 15, 16 so all 20 clubs have full 5-GW FDR
    rounds_pairs = {
        14: [
            ("2027-01-03T15:00:00+02:00", "abugir", "elgouna"),
            ("2027-01-03T17:30:00+02:00", "ghazl", "modernsport"),
            ("2027-01-03T19:30:00+02:00", "almasry", "elqanah"),
            ("2027-01-04T15:00:00+02:00", "petrojet", "enppi"),
            ("2027-01-04T17:30:00+02:00", "nbe", "wadidegla"),
            ("2027-01-04T19:30:00+02:00", "asyut", "mokawloon"),
            ("2027-01-05T15:00:00+02:00", "smouha", "alahly"),
            ("2027-01-05T17:30:00+02:00", "zamalek", "zed"),
            ("2027-01-05T19:30:00+02:00", "ceramica", "pyramids"),
            ("2027-01-05T20:00:00+02:00", "ittihad", "talaea"),
        ],
        15: [
            ("2027-01-10T15:00:00+02:00", "elgouna", "asyut"),
            ("2027-01-10T17:30:00+02:00", "modernsport", "abugir"),
            ("2027-01-10T19:30:00+02:00", "elqanah", "ghazl"),
            ("2027-01-11T15:00:00+02:00", "enppi", "almasry"),
            ("2027-01-11T17:30:00+02:00", "wadidegla", "petrojet"),
            ("2027-01-11T19:30:00+02:00", "mokawloon", "nbe"),
            ("2027-01-12T15:00:00+02:00", "talaea", "smouha"),
            ("2027-01-12T17:30:00+02:00", "zed", "ceramica"),
            ("2027-01-12T19:30:00+02:00", "pyramids", "ittihad"),
            ("2027-01-12T20:00:00+02:00", "alahly", "zamalek"),
        ],
        16: [
            ("2027-01-17T15:00:00+02:00", "asyut", "modernsport"),
            ("2027-01-17T17:30:00+02:00", "abugir", "elqanah"),
            ("2027-01-17T19:30:00+02:00", "ghazl", "enppi"),
            ("2027-01-18T15:00:00+02:00", "almasry", "wadidegla"),
            ("2027-01-18T17:30:00+02:00", "petrojet", "mokawloon"),
            ("2027-01-18T19:30:00+02:00", "nbe", "elgouna"),
            ("2027-01-19T15:00:00+02:00", "ittihad", "zed"),
            ("2027-01-19T17:30:00+02:00", "smouha", "pyramids"),
            ("2027-01-19T19:30:00+02:00", "zamalek", "talaea"),
            ("2027-01-19T20:00:00+02:00", "ceramica", "alahly"),
        ],
    }
    # Fix GW16 unique pairings so no team appears twice
    rounds_pairs[16] = [
        ("2027-01-17T15:00:00+02:00", "asyut", "modernsport"),
        ("2027-01-17T17:30:00+02:00", "abugir", "elqanah"),
        ("2027-01-17T19:30:00+02:00", "ghazl", "enppi"),
        ("2027-01-18T15:00:00+02:00", "almasry", "wadidegla"),
        ("2027-01-18T17:30:00+02:00", "petrojet", "mokawloon"),
        ("2027-01-18T19:30:00+02:00", "nbe", "elgouna"),
        ("2027-01-19T15:00:00+02:00", "ceramica", "ittihad"),
        ("2027-01-19T17:30:00+02:00", "zed", "talaea"),
        ("2027-01-19T19:30:00+02:00", "pyramids", "alahly"),
        ("2027-01-19T20:00:00+02:00", "zamalek", "smouha"),
    ]
    out = []
    for rnd, items in rounds_pairs.items():
        for idx, (kickoff, h, a) in enumerate(items, 1):
            hc = club_map[h]
            feat = 1 if (h in ("alahly", "zamalek", "pyramids") and a in ("alahly", "zamalek", "pyramids")) else 0
            out.append((
                f"r{rnd}-{idx}", rnd, kickoff, h, a, "UPCOMING", None, None,
                hc["stadium_en"], hc["stadium_ar"], "ON Time Sports 1" if idx % 2 else "ON Time Sports 2", feat
            ))
    return out


def seed_database(force: bool = False) -> None:
    init_db()
    generate_all_assets(CLUBS)

    conn = get_connection()
    cur = conn.cursor()

    existing_clubs = cur.execute("SELECT COUNT(*) FROM clubs").fetchone()[0]
    if existing_clubs > 0 and not force:
        conn.close()
        return

    if force:
        cur.executescript(
            """
            DELETE FROM transfers_log;
            DELETE FROM squad_picks;
            DELETE FROM chips_usage;
            DELETE FROM league_members;
            DELETE FROM leagues;
            DELETE FROM managers;
            DELETE FROM player_gw_stats;
            DELETE FROM fixtures;
            DELETE FROM players;
            DELETE FROM gameweek_state;
            DELETE FROM clubs;
            """
        )

    club_map = {c["id"]: c for c in CLUBS}

    for c in CLUBS:
        cur.execute(
            """
            INSERT INTO clubs (
                id, fotmob_id, name_en, name_ar, short_en, city_en, city_ar,
                stadium_en, stadium_ar, primary_color, secondary_color, accent_color,
                text_on_primary, kit_manufacturer, kit_pattern, kit_description,
                gk_primary, gk_secondary, logo_remote_url, logo_local_path,
                home_kit_path, gk_kit_path, played, won, drawn, lost, gf, ga, pts, fdr_rating
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                c["id"], c["fotmob_id"], c["name_en"], c["name_ar"], c["short_en"],
                c["city_en"], c["city_ar"], c["stadium_en"], c["stadium_ar"],
                c["primary_color"], c["secondary_color"], c["accent_color"], c["text_on_primary"],
                c["kit_manufacturer"], c["kit_pattern"], c["kit_description"],
                c["gk_primary"], c["gk_secondary"],
                f"https://images.fotmob.com/image_resources/logo/teamlogo/{c['fotmob_id']}.png",
                f"/assets/logos/{c['id']}.svg",
                f"/assets/kits/{c['id']}_home.svg",
                f"/assets/kits/{c['id']}_gk.svg",
                c["played"], c["won"], c["drawn"], c["lost"], c["gf"], c["ga"], c["pts"], c["fdr_rating"],
            ),
        )

    all_fixtures = FIXTURES_SEED + _extra_rounds_fixtures(club_map)
    cur.executemany(
        """
        INSERT INTO fixtures (
            id, round, kickoff, home_id, away_id, status, home_score, away_score,
            venue_en, venue_ar, broadcaster, featured
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        all_fixtures,
    )

    gameweeks = [
        (10, "Gameweek 10", "FINISHED", "2026-12-08T15:00:00+02:00", 51, 96, 0),
        (11, "Gameweek 11", "FINISHED", "2026-12-14T13:30:00+02:00", 54, 104, 0),
        (12, "Gameweek 12", "OPEN", "2026-12-22T13:30:00+02:00", 0, 0, 1),
        (13, "Gameweek 13", "UPCOMING", "2026-12-27T13:30:00+02:00", 0, 0, 0),
        (14, "Gameweek 14", "UPCOMING", "2027-01-03T13:30:00+02:00", 0, 0, 0),
        (15, "Gameweek 15", "UPCOMING", "2027-01-10T13:30:00+02:00", 0, 0, 0),
        (16, "Gameweek 16", "UPCOMING", "2027-01-17T13:30:00+02:00", 0, 0, 0),
    ]
    cur.executemany(
        "INSERT INTO gameweek_state (gw, name, status, deadline, average_pts, highest_pts, is_current) VALUES (?,?,?,?,?,?,?)",
        gameweeks,
    )

    rng = random.Random(202627)
    slug_to_id: Dict[str, int] = {}

    # Build opponent map for GW 11
    gw11_opp: Dict[str, tuple] = {}
    for fx in all_fixtures:
        if fx[1] == 11:
            gw11_opp[fx[3]] = (club_map[fx[4]]["short_en"], 1, fx[6], fx[7])
            gw11_opp[fx[4]] = (club_map[fx[3]]["short_en"], 0, fx[7], fx[6])

    for cid, plist in PLAYERS_BY_CLUB.items():
        for name, short_name, pos, price, form, total_pts, gw_pts, own, goals, assists, cs, shirt in plist:
            slug = f"{cid}_{short_name.lower().replace(' ', '_').replace('.', '')}"
            mins = min(990, max(180, int((total_pts / 6.5) * 90))) if total_pts > 15 else 180
            saves = rng.randint(18, 38) if pos == "GKP" and total_pts > 20 else 0
            bonus = max(0, total_pts // 12)
            yc = rng.randint(0, 3)

            cur.execute(
                """
                INSERT INTO players (
                    slug, name, short_name, club_id, position, price, form,
                    total_points, gw_points, ownership, minutes, goals, assists,
                    clean_sheets, saves, bonus, yellow_cards, shirt_number
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (slug, name, short_name, cid, pos, price, form, total_pts, gw_pts, own, mins, goals, assists, cs, saves, bonus, yc, shirt),
            )
            pid = cur.lastrowid
            slug_to_id[slug] = pid

            # Seed GW 11 detailed breakdown
            opp_short, is_home, gf, ga = gw11_opp.get(cid, ("BYE", 1, 0, 0))
            gw_min = 90 if gw_pts > 0 else 0
            gw_cs = 1 if (gw_min >= 60 and ga == 0 and pos in ("GKP", "DEF", "MID")) else 0
            gw_goals = 1 if (gw_pts >= 8 and pos in ("MID", "FWD")) else (2 if gw_pts >= 13 else 0)
            gw_assists = 1 if (gw_pts in (6, 7, 9, 11, 13) and pos != "GKP") else 0
            gw_saves = 4 if (pos == "GKP" and gw_pts >= 6) else 0
            gw_bonus = 3 if gw_pts >= 11 else (2 if gw_pts >= 8 else (1 if gw_pts >= 6 else 0))

            cur.execute(
                """
                INSERT INTO player_gw_stats (
                    player_id, gw, opponent_short, is_home, minutes, goals, assists,
                    clean_sheet, goals_conceded, saves, yellow_cards, bonus, points
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (pid, 11, opp_short, is_home, gw_min, gw_goals, gw_assists, gw_cs, ga or 0, gw_saves, 0, gw_bonus, gw_pts),
            )

    # Create default user manager with explicit id = 1
    now_iso = datetime.now(timezone.utc).isoformat()
    cur.execute(
        """
        INSERT INTO managers (
            id, email, password_hash, team_name, manager_name, favorite_club_id, bank, free_transfers,
            total_points, gw_points, overall_rank, formation, created_at
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            1,
            "youssef@eplfantasy.eg",
            hash_password("demo1234"),
            "Cairo Pharaohs",
            "Youssef Hassan",
            "alahly",
            1.8,
            2,
            742,
            92,
            1420,
            "3-4-3",
            now_iso,
        ),
    )
    manager_id = 1

    # Valid 15-player starting squad (<= 3 per club, 2 GKP, 5 DEF, 5 MID, 3 FWD, affordable <= 100.0M)
    default_picks = [
        # Starters (3-4-3): 1 GKP, 3 DEF, 4 MID, 3 FWD
        ("alahly_el_shenawy", 0, 1, 0, 0, 0),
        ("pyramids_m_chibi", 1, 1, 0, 0, 0),
        ("zamalek_fatouh", 2, 1, 0, 0, 0),
        ("almasry_el_mohamady", 3, 1, 0, 0, 0),
        ("alahly_zizo", 4, 1, 0, 1, 0),         # Captain
        ("alahly_e_ashour", 5, 1, 0, 0, 0),
        ("pyramids_m_fathi", 6, 1, 0, 0, 1),     # Vice
        ("ceramica_belhadji", 7, 1, 0, 0, 0),
        ("pyramids_mayele", 8, 1, 0, 0, 0),
        ("zamalek_dabbagh", 9, 1, 0, 0, 0),
        ("zed_s_hussein", 10, 1, 0, 0, 0),
        # Bench: 1 GKP + 2 DEF + 1 MID
        ("smouha_mayhoub", 11, 0, 0, 0, 0),
        ("ittihad_m_ibrahim", 12, 0, 1, 0, 0),
        ("enppi_kalosha", 13, 0, 2, 0, 0),
        ("zed_m_saad", 14, 0, 3, 0, 0),
    ]

    squad_cost = 0.0
    gw11_team_pts = 0
    for slug, slot_idx, is_starter, bench_order, is_cap, is_vice in default_picks:
        pid = slug_to_id[slug]
        row = cur.execute("SELECT price, gw_points FROM players WHERE id = ?", (pid,)).fetchone()
        squad_cost += row["price"]
        if is_starter:
            gw11_team_pts += row["gw_points"] * (2 if is_cap else 1)
        cur.execute(
            """
            INSERT INTO squad_picks (manager_id, player_id, slot_index, is_starter, bench_order, is_captain, is_vice)
            VALUES (?,?,?,?,?,?,?)
            """,
            (manager_id, pid, slot_idx, is_starter, bench_order, is_cap, is_vice),
        )

    # Set initial bank accurately relative to 105.0M starting cap or realistic value gained (100M base + gains)
    # Keep bank positive and consistent with total value
    bank_val = round(max(1.5, 108.0 - squad_cost), 1)
    cur.execute(
        "UPDATE managers SET bank = ?, gw_points = ? WHERE id = ?",
        (bank_val, gw11_team_pts, manager_id),
    )

    chips = [
        (manager_id, "wildcard", "Wildcard", "Unlimited free transfers for GW12", "AVAILABLE", None),
        (manager_id, "free_hit", "Free Hit", "Temporary 1-week squad reset", "AVAILABLE", None),
        (manager_id, "bench_boost", "Bench Boost", "All 4 bench players score points", "AVAILABLE", None),
        (manager_id, "triple_captain", "Triple Captain", "Captain scores 3x points", "AVAILABLE", None),
    ]
    cur.executemany(
        "INSERT INTO chips_usage (manager_id, chip_key, chip_name, description, status, used_gw) VALUES (?,?,?,?,?,?)",
        chips,
    )

    # Seed Leagues & Standings
    leagues = [
        ("Cairo Derby League", "CLASSIC", "CAI-2627", manager_id),
        ("Egypt Overall", "GLOBAL", "EPL-ALL1", manager_id),
        ("Alexandria Managers", "CLASSIC", "ALX-2027", manager_id),
        ("Nile Champions H2H", "H2H", "H2H-NILE", manager_id),
    ]
    league_ids = []
    for lname, ltype, code, owner in leagues:
        cur.execute("INSERT INTO leagues (name, league_type, invite_code, created_by) VALUES (?,?,?,?)", (lname, ltype, code, owner))
        league_ids.append(cur.lastrowid)

    cairo_members = [
        (league_ids[0], None, "Zamalek Knights FC", "Karim El Masry", 84, 756, 1, 0),
        (league_ids[0], manager_id, "Cairo Pharaohs", "Youssef Hassan", gw11_team_pts, 742, 3, 1),
        (league_ids[0], None, "Red Devils 1907", "Omar Tarek", 79, 735, 2, 0),
        (league_ids[0], None, "30 June Falcons", "Nour Eldin", 71, 718, 4, 0),
        (league_ids[0], None, "Maadi Tacticians", "Salma Sherif", 68, 704, 5, 0),
        (league_ids[0], None, "Giza Pyramids XI", "Hossam Adel", 63, 689, 6, 0),
    ]
    global_members = [
        (league_ids[1], None, "Nile Kings Pro", "Ahmed Samir", 94, 812, 1, 0),
        (league_ids[1], None, "Luxor Scorpions", "Mina Magdy", 88, 795, 2, 0),
        (league_ids[1], None, "Port Said Eagles", "Mostafa Gamal", 81, 768, 3, 0),
        (league_ids[1], manager_id, "Cairo Pharaohs", "Youssef Hassan", gw11_team_pts, 742, 5, 1),
        (league_ids[1], None, "Aswan Suns", "Tarek Zaki", 74, 731, 4, 0),
    ]
    alex_members = [
        (league_ids[2], manager_id, "Cairo Pharaohs", "Youssef Hassan", gw11_team_pts, 742, 1, 1),
        (league_ids[2], None, "Borg El Arab XI", "Seif El Din", 77, 729, 2, 0),
        (league_ids[2], None, "Sidi Gaber FC", "Ziad Khaled", 70, 712, 3, 0),
        (league_ids[2], None, "Smouha Waves", "Heba Nabil", 66, 694, 4, 0),
    ]
    h2h_members = [
        (league_ids[3], manager_id, "Cairo Pharaohs", "Youssef Hassan", gw11_team_pts, 27, 1, 1),
        (league_ids[3], None, "Zamalek Knights FC", "Karim El Masry", 84, 24, 2, 0),
        (league_ids[3], None, "Red Devils 1907", "Omar Tarek", 79, 22, 3, 0),
        (league_ids[3], None, "Borg El Arab XI", "Seif El Din", 77, 19, 4, 0),
    ]
    cur.executemany(
        "INSERT INTO league_members (league_id, manager_id, team_name, manager_name, gw_points, total_points, prev_rank, is_user) VALUES (?,?,?,?,?,?,?,?)",
        cairo_members + global_members + alex_members + h2h_members,
    )

    conn.commit()
    conn.close()


def provision_new_manager(conn, manager_id: int, favorite_club_id: str) -> None:
    """Provisions a valid 15-player 2026/27 squad, 4 chips, and Egypt Overall membership for a new user."""
    cur = conn.cursor()
    all_players = [dict(r) for r in cur.execute("SELECT * FROM players ORDER BY total_points DESC, price ASC").fetchall()]

    # Pick 2 GKP, 5 DEF, 5 MID, 3 FWD keeping <= 3 per club and total <= 98.5M so user has >= 1.5M bank
    quotas = {"GKP": 2, "DEF": 5, "MID": 5, "FWD": 3}
    chosen: Dict[str, List[Dict[str, Any]]] = {"GKP": [], "DEF": [], "MID": [], "FWD": []}
    club_counts: Dict[str, int] = {}
    chosen_ids = set()

    # Prioritize up to 2 stars from favorite club first (different positions if possible)
    fav_candidates = [p for p in all_players if p["club_id"] == favorite_club_id]
    for p in fav_candidates:
        pos = p["position"]
        if len(chosen[pos]) < quotas[pos] and club_counts.get(p["club_id"], 0) < 2 and p["price"] <= 10.5:
            chosen[pos].append(p)
            chosen_ids.add(p["id"])
            club_counts[p["club_id"]] = club_counts.get(p["club_id"], 0) + 1
            if sum(len(v) for v in chosen.values()) >= 2:
                break

    # Fill remaining slots from mid-price & top-value players across league
    for pos, need in quotas.items():
        pool = [p for p in all_players if p["position"] == pos and p["id"] not in chosen_ids]
        # Blend value & stars so total cost stays under 100.0M
        for p in pool:
            if len(chosen[pos]) >= need:
                break
            cid = p["club_id"]
            if club_counts.get(cid, 0) >= 3:
                continue
            current_cost = sum(x["price"] for lst in chosen.values() for x in lst)
            remaining_slots = 15 - sum(len(v) for v in chosen.values()) - 1
            if current_cost + p["price"] + remaining_slots * 4.2 > 99.0:
                continue
            chosen[pos].append(p)
            chosen_ids.add(p["id"])
            club_counts[cid] = club_counts.get(cid, 0) + 1

    # Fallback in case budget filter skipped too many
    for pos, need in quotas.items():
        pool = sorted(
            [p for p in all_players if p["position"] == pos and p["id"] not in chosen_ids],
            key=lambda x: x["price"],
        )
        for p in pool:
            if len(chosen[pos]) >= need:
                break
            if club_counts.get(p["club_id"], 0) >= 3:
                continue
            chosen[pos].append(p)
            chosen_ids.add(p["id"])
            club_counts[p["club_id"]] = club_counts.get(p["club_id"], 0) + 1

    # Arrange 3-4-3 starters + 4 bench
    starters = (
        chosen["GKP"][:1]
        + chosen["DEF"][:3]
        + chosen["MID"][:4]
        + chosen["FWD"][:3]
    )
    bench = (
        chosen["GKP"][1:2]
        + chosen["DEF"][3:5]
        + chosen["MID"][4:5]
    )

    squad_cost = sum(p["price"] for p in starters + bench)
    bank = round(max(1.0, 100.0 - squad_cost), 1)

    for idx, p in enumerate(starters):
        cur.execute(
            """
            INSERT INTO squad_picks (manager_id, player_id, slot_index, is_starter, bench_order, is_captain, is_vice)
            VALUES (?,?,?,?,?,?,?)
            """,
            (manager_id, p["id"], idx, 1, 0, 1 if idx == 4 else 0, 1 if idx == 8 else 0),
        )
    for b_idx, p in enumerate(bench):
        cur.execute(
            """
            INSERT INTO squad_picks (manager_id, player_id, slot_index, is_starter, bench_order, is_captain, is_vice)
            VALUES (?,?,?,?,?,?,?)
            """,
            (manager_id, p["id"], 11 + b_idx, 0, b_idx, 0, 0),
        )

    cur.execute("UPDATE managers SET bank = ?, gw_points = 0, total_points = 0 WHERE id = ?", (bank, manager_id))

    chips = [
        (manager_id, "wildcard", "Wildcard", "Unlimited free transfers for GW12", "AVAILABLE", None),
        (manager_id, "free_hit", "Free Hit", "Temporary 1-week squad reset", "AVAILABLE", None),
        (manager_id, "bench_boost", "Bench Boost", "All 4 bench players score points", "AVAILABLE", None),
        (manager_id, "triple_captain", "Triple Captain", "Captain scores 3x points", "AVAILABLE", None),
    ]
    cur.executemany(
        "INSERT INTO chips_usage (manager_id, chip_key, chip_name, description, status, used_gw) VALUES (?,?,?,?,?,?)",
        chips,
    )

    # Auto-enroll in Egypt Overall global league
    mgr = cur.execute("SELECT team_name, manager_name, gw_points, total_points FROM managers WHERE id = ?", (manager_id,)).fetchone()
    global_league = cur.execute("SELECT id FROM leagues WHERE league_type = 'GLOBAL' ORDER BY id ASC LIMIT 1").fetchone()
    if global_league:
        cur.execute(
            "INSERT INTO league_members (league_id, manager_id, team_name, manager_name, gw_points, total_points, prev_rank, is_user) VALUES (?,?,?,?,?,?,?,?)",
            (global_league["id"], manager_id, mgr["team_name"], mgr["manager_name"], mgr["gw_points"], mgr["total_points"], 1, 1),
        )


if __name__ == "__main__":
    seed_database(force=True)
    print("Database seeded and 2026/27 kits/logos generated successfully.")
