"""Bots. Each one is a class; the runner makes a new instance for every game."""
from typing import Dict, Type

from src.bots.bot import Bot
from src.bots.expectimax import ExpectimaxBot
from src.bots.greedy import DensestCornerBot, HighestMergeBot, MostMergesBot, MostSpaceBot
from src.bots.random import RandomBot

BOTS: Dict[str, Type[Bot]] = {
    "random": RandomBot,
    "most_merges": MostMergesBot,
    "highest_merge": HighestMergeBot,
    "most_space": MostSpaceBot,
    "densest_corner": DensestCornerBot,
    "expectimax": ExpectimaxBot,
}
