class SharedConfig:
    STANDARD_SEASON: dict[str, str] = {
        "Type": "media_type",
        "Name": "name",
        "Director (s)": "staff.director",
        "Composer (s)": "staff.composer",
        "Release Year": "year",
        "Studio": "studio",
        "Production": "production",
        "Network": "network",
        "Source": "source",
        "Format": "format",
        "Genre": "genre",
        "Licensor": "licensor",
        "Season": "attributes.season",
        "Total Episode": "attributes.total_episode",
        "Release Group": "attributes.release_group",
        "Master Type": "attributes.master_type",
        "Composition Tag": "attributes.composition_tag",
    }

    COUR_SEASON: dict[str, str] = {
        "Type": "media_type",
        "Name": "name",
        "Director (s)": "staff.director",
        "Composer (s)": "staff.composer",
        "Release Year": "year",
        "Studio": "studio",
        "Production": "production",
        "Network": "network",
        "Source": "source",
        "Format": "format",
        "Genre": "genre",
        "Licensor": "licensor",
        "Season": "attributes.season",
        "Total Episode": "attributes.total_episode",
        "Cour": "attributes.cour",
        "Cour Length": "attributes.cour_length",
        "Release Group": "attributes.release_group",
        "Master Type": "attributes.master_type",
        "Composition Tag": "attributes.composition_tag",
    }

    MINI_SEASON: dict[str, str] = {
        "Type": "media_type",
        "Name": "name",
        "Director (s)": "staff.director",
        "Composer (s)": "staff.composer",
        "Release Year": "year",
        "Studio": "studio",
        "Production": "production",
        "Network": "network",
        "Source": "source",
        "Format": "format",
        "Genre": "genre",
        "Licensor": "licensor",
        "Total Episode": "attributes.total_episode",
        "Release Group": "attributes.release_group",
        "Master Type": "attributes.master_type",
        "Composition Tag": "attributes.composition_tag",
    }

    VIEW_SCHEMA: dict[str, dict[str, str]] = {
        "STANDARD_SEASON": STANDARD_SEASON,
        "COUR_SEASON": COUR_SEASON,
        "MINI_SEASON": MINI_SEASON,
    }

    PIVOT_MAP: dict[tuple[str, ...], str] = {
        (
            "cour",
            "cour_length",
        ): "COUR_SEASON",
        ("season", "total_episode"): "STANDARD_SEASON",
        ("year", "total_episode"): "MINI_SEASON",
    }


shared_config = SharedConfig()
