from typing import Any


class Config:
    MOVIE_IDENTITY_SCHEMA: list = [
        {"key": "name", "label": "Media Name"},
        {"key": "year", "label": "Release Year", "cast": "int"},
    ]

    MOVIE_BRANCHING_SELECTOR_SCHEMA: list = [
        {
            "key": "movie_branch",
            "label": "Is it Standalone (s), Series-Linked (l), Universe-Linked (u), or Sequential (q)?",
        }
    ]

    UNIVERSE_SUB_TYPE_SCHEMA: list = [
        {
            "key": "universe_type",
            "label": "Is it a Franchise (f), Shared-Verse (v), or Crossover (c)?",
        }
    ]
