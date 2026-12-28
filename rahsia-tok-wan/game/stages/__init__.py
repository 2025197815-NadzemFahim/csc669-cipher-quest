"""
The five stages. Each file has the screen (or screens) for one stage of the brief.

Every stage:
- reads what earlier stages stored in the GameState,
- calls the algorithms in algorithms/ to do the real work,
- asks its question with ask(), and answers with right() or wrong(),
- stores its results in the GameState for the next stage.
"""
