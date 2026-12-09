"""Sources used only by the Olive Index & Phenology Calendar (merged with sources.SOURCES)."""
GH = "https://github.com/msoliman1975/agripulse/blob/main/"

IDX_SOURCES = {
 # AgriPulse platform (read from the code base)
 "ap_idx": ("AgriPulse code: satellite index formulas, polarity and band sets — backend/app/modules/indices/computation.py (10 Sentinel-2 indices + LST, CWSI, SMI from Landsat)", GH + "backend/app/modules/indices/computation.py"),
 "ap_cat": ("AgriPulse code: indices catalogue seeds (formulas, value ranges) — migrations 0008, 0027, 0061, 0066, 0068", GH + "backend/migrations/public/versions/0066_seed_landsat_thermal_catalog.py"),
 "ap_wx": ("AgriPulse code: weather indices catalogue — migrations 0037, 0049, 0062, 0065 (12 weather indices)", GH + "backend/migrations/public/versions/0062_weather_gap_audit_indices.py"),
 "ap_der": ("AgriPulse code: weather derived signals — backend/app/modules/weather/derivations.py (daily min/max/mean temperature, ET0, GDD base 10 and base 15, rolling rainfall)", GH + "backend/app/modules/weather/derivations.py"),
 "ap_trend": ("AgriPulse code: index trend — backend/app/modules/indices/trends.py (30-day slope and delta; dead-band 0.02 called 'stable')", GH + "backend/app/modules/indices/trends.py"),
 "ap_crop": ("AgriPulse code: Egyptian crop catalogue — migration 0006 (olive: indices NDVI and NDRE; no stages, sizes or bands yet)", GH + "backend/migrations/public/versions/0006_seed_egyptian_crops.py"),
 "ap_mango": ("AgriPulse report: mango index guide to decision trees — tree-size axis (small < 4 years, medium 4–8, large > 8) and 10 m band table", GH + "docs/reports/mango-index-guide-decision-trees.md"),
 "ap_medj_bands": ("AgriPulse Medjool spectral indices workbook v2.0 (AgriPulse_Medjool_Indices_3m_EN.xlsx, supplied by the user; link is the Medjool calendar built from it): 12 indices × 3 sizes × 7 stages at 3 m; class-scale method; PlanetScope band limits", "https://claude.ai/artifact/Bs9L2B172qJqrQuywokUNt"),
 "ap_medj_cal": ("AgriPulse Medjool index calendar (report structure, ±0.02 trend reading, size tables)", "https://claude.ai/artifact/Bs9L2B172qJqrQuywokUNt"),
 "olive_manual": ("Organic Olive Production Manual for Egypt, Edition 1.4 (AgriPulse) — phenology chapter 7, weekly plans, phases", "https://claude.ai/artifact/PqiPBy3PBPTpjLZvzM6QCN"),
 # imagery and index science
 "planet": ("Planet Labs — PlanetScope product documentation (SuperDove: 8 bands 431–885 nm incl. red edge; no SWIR, no thermal; 3 m)", "https://docs.planet.com/data/imagery/planetscope/"),
 "usgs_ndvi": ("USGS — NDVI, the foundation for remote sensing phenology (NDVI classes)", "https://www.usgs.gov/special-topics/remote-sensing-phenology"),
 "gao": ("Gao, B.-C. (1996). NDWI — a normalized difference water index for remote sensing of vegetation liquid water from space. Remote Sens. Environ. 58: 257–266", "https://doi.org/10.1016/S0034-4257(96)00067-3"),
 "huete": ("Huete, A.R. (1988). A soil-adjusted vegetation index (SAVI). Remote Sens. Environ. 25: 295–309", "https://doi.org/10.1016/0034-4257(88)90106-X"),
 "gutman": ("Gutman, G. & Ignatov, A. (1998). The derivation of the green vegetation fraction from NOAA/AVHRR data for use in numerical weather prediction models. Int. J. Remote Sens. 19(8): 1533–1543 (two-end-member linear mixing of NDVI)", "https://doi.org/10.1080/014311698215333"),
 "xiao": ("Xiao, J. & Moody, A. (2005). A comparison of methods for estimating fractional green vegetation cover within a desert-to-upland transition zone. Remote Sens. Environ. 98: 237–250", "https://globalecology.sr.unh.edu/papers/2005/Xiao_RSE_2005.pdf"),
 "chouari": ('Chouari, W. (2024). Assessment of vegetation cover changes and the contributing factors in the Al-Ahsa Oasis using NDVI. Regional Sustainability 5(1): 100111', 'https://doi.org/10.1016/j.regsus.2024.03.005'),
 "aldakheel": ("Aldakheel, Y.Y. (2011). Assessing NDVI spatial pattern as related to irrigation and soil salinity management in Al-Hassa Oasis. J. Indian Soc. Remote Sens. 39: 171–180", "https://link.springer.com/article/10.1007/s12524-010-0057-z"),
 "cantini": ('Cantini, C., Nepi, P.E., Avola, G. & Riggi, E. (2023). Direct and indirect ground estimation of leaf area index to support interpretation of NDVI data from satellite images in hedgerow olive orchards. Smart Agricultural Technology 5: 100267', 'https://doi.org/10.1016/j.atech.2023.100267'),
 "jaen": ('Jurado, J.M., Ortega, L., Cubillas, J.J. & Feito, F.R. (2020). Multispectral mapping on 3D models and multi-temporal monitoring for individual characterization of olive trees. Remote Sensing 12(7): 1106', 'https://doi.org/10.3390/rs12071106'),
 "sicilyfc": ('Roma, E., Orlando, S., Carella, A., Lo Bianco, R., Massenti, R. & Catania, P. (2025). Fraction cover estimation using drone-based multispectral images in six olive cultivars and different planting systems: a case study in Sicily. Smart Agricultural Technology 12: 101323', 'https://doi.org/10.1016/j.atech.2025.101323'),
 "plos26": ('Gristina, L., Barone, E. & Scalenghe, R. (2026). Olive orchard intensification compromises soil water erosion control in a semi-arid environment. PLoS One 21(4): e0346675', 'https://doi.org/10.1371/journal.pone.0346675'),
 "iberia": ('Crespo, N., Pádua, L., Paredes, P., Rebollo, F.J., Moral, F.J., Santos, J.A. & Fraga, H. (2025). Spatial–temporal dynamics of vegetation indices in response to drought across two traditional olive orchard regions in the Iberian Peninsula. Sensors 25(6): 1894', 'https://doi.org/10.3390/s25061894'),
 "ystem": ("Carella, A., Massenti, R., Marra, F.P., Catania, P., Roma, E. & Lo Bianco, R. (2024). Combining proximal and remote sensing to assess 'Calatina' olive water status. Front. Plant Sci. 15: 1448656", 'https://doi.org/10.3389/fpls.2024.1448656'),
 "berni": ("Berni, J.A.J., Zarco-Tejada, P.J., Sepulcre-Cantó, G., Fereres, E. & Villalobos, F. (2009). Mapping canopy conductance and CWSI in olive orchards using high resolution thermal remote sensing imagery. Remote Sens. Environ. 113: 2380–2388", "https://quantalab.ias.csic.es/pdf/paper_berni_RSE_2009.pdf"),
 "testi": ("Testi, L., Villalobos, F.J. & Orgaz, F. (2004) / Orgaz et al. (2006). Water requirements of olive orchards: crop coefficient related to ground cover (linear relation valid up to 25% ground cover)", "https://core.ac.uk/download/83124636.pdf"),
 "egs2": ('Abuarab, M.M. et al. (2026). Sustainable management of olive trees under saline irrigation and soil conditions using micro-irrigation systems and remote sensing (Picual, Regwa, El-Beheira, Egypt; Sentinel-2). Irrigation Science 44: 43', 'https://doi.org/10.1007/s00271-025-01077-y'),
 "rsreview": ('Marques, P., Pádua, L., Sousa, J.J. & Fernandes-Silva, A. (2024). Advancements in remote sensing imagery applications for precision management in olive growing: a systematic review. Remote Sensing 16(8): 1324', 'https://doi.org/10.3390/rs16081324'),
 "rosatirev": ('Rosati, A., Lodolini, E.M. & Famiani, F. (2023). From flower to fruit: fruit growth and development in olive (Olea europaea L.) — a review. Front. Plant Sci. 14: 1276178', 'https://doi.org/10.3389/fpls.2023.1276178'),
}
