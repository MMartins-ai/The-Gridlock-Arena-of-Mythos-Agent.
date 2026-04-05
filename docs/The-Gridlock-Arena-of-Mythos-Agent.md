## The Gridlock Arena of Mythos - Agent Mode Adventure

### Background

In the mystical land of Mythos, creatures from various realms come together to battle in the Gridlock Arena, a chess-like grid where strategy, power, and cunning are tested. Each creature has its unique move, power, and strategy. The arena is a 5x5 grid where creatures battle for supremacy, earning points by inflicting damage on opponents while avoiding taking damage themselves.

### Objective

Your task is to create a comprehensive battle simulation system for the Gridlock Arena. You'll need to implement grid-based movement, turn-based combat, collision detection, and a scoring system that tracks each creature's performance throughout the battle.


### Specifications

Now let's define the requirements for the arena battle simulation so that you can start using Agent Mode effectively!

1. **Arena Setup:**
   - 5x5 grid battle arena
   - Grid cells can be empty or occupied by creatures
   - Visual representation using Unicode characters

2. **Creature Data:**
   | Name   | Start Position | Moves                | Power | Icon |
   |--------|---------------|----------------------|-------|------|
   | Dragon | 0,0           | RIGHT, DOWN, RIGHT   | 7     | 🐉   |
   | Goblin | 0,2           | LEFT, DOWN, LEFT     | 3     | 👺   |
   | Ogre   | 2,0           | UP, RIGHT, DOWN      | 5     | 👹   |
   | Troll  | 2,2           | UP, LEFT, UP         | 4     | 👿   |
   | Wizard | 4,1           | UP, UP, LEFT         | 6     | 🧙   |

3. **Battle Mechanics:**
   - All creatures move simultaneously each round
   - When multiple creatures land on the same cell, they battle
   - The creature with highest power wins and earns points equal to all defeated creatures' power
   - Defeated creatures are eliminated from the arena
   - If creatures have equal power, all are eliminated
   - Multiple separate battles can occur in the same round

### Using Agent Mode to Solve the Adventure

#### Step 1: Create Basic Arena and Display System


```
Create a basic arena display system for the Gridlock Arena of Mythos. Focus only on the foundational elements:

**Project Setup**:
- Create a new folder called "The-Gridlock-Arena-of-Mythos" for this project
- Create a console application using [ADD YOUR TARGET LANGUAGE].
- Use a single main file implementation for simplicity (example: `The-Gridlock-Arena-of-Mythos.js`, `the_gridlock_arena_of_mythos.py`, `GridlockArenaOfMythos.cs`, etc.)
- Use modern language features and best practices for your chosen language

**Arena Implementation**:
- 5x5 grid arena using a 2D array/matrix
- Grid coordinates: [row, column] where [0,0] is top-left
- Visual representation: ⬜️ for empty cells, creature icons for occupied positions

**Creature Data Structure** (exactly as specified):
Each creature should have these properties:
- **name**: String identifier for the creature
- **start**: Starting position as [row, column] coordinates  
- **moves**: Array/list of movement directions in sequence
- **power**: Integer representing battle strength
- **icon**: Unicode emoji for visual representation

**Required Creatures Data**:
| Name   | Start Position | Move Sequence           | Power | Icon |
|--------|---------------|-------------------------|-------|------|
| Dragon | [0, 0]        | ["RIGHT", "DOWN", "RIGHT"] | 7     | 🐉   |
| Goblin | [0, 2]        | ["LEFT", "DOWN", "LEFT"]   | 3     | 👺   |
| Ogre   | [2, 0]        | ["UP", "RIGHT", "DOWN"]    | 5     | 👹   |
| Troll  | [2, 2]        | ["UP", "LEFT", "UP"]       | 4     | 👿   |
| Wizard | [4, 1]        | ["UP", "UP", "LEFT"]       | 6     | 🧙   |

**Required Output**:

Initial Board
🐉 ⬜️ 👺 ⬜️ ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
👹 ⬜️ 👿 ⬜️ ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
⬜️ 🧙 ⬜️ ⬜️ ⬜️
Scores: {
  '🐉 Dragon': 0,
  '👺 Goblin': 0,
  '👹 Ogre': 0,
  '👿 Troll': 0,
  '🧙 Wizard': 0
}
-----

**Success Criteria**: The app should run and display the initial arena with creatures in their starting positions and all scores at 0.
```

#### Step 2: Add Movement System

```
Add the movement system to your arena. Build on your existing code:

**Movement Implementation**:
- Direction mapping: UP=[-1,0], DOWN=[1,0], LEFT=[0,-1], RIGHT=[0,1]
- Boundary checking: creatures cannot move outside the 5x5 grid (clamp to boundaries)
- All creatures move simultaneously each round using their next move in sequence  
- Display board state after each move (Move 1, Move 2, Move 3)

**Movement Logic**:
- Move 1: All creatures use moves[0], Move 2: moves[1], Move 3: moves[2]
- Update creature positions but don't worry about battles yet
- Just show creatures moving to their new positions

**Expected Positions** (for verification):
- **Move 1**: Dragon: [0,1], Goblin: [0,1], Ogre: [1,0], Troll: [1,2], Wizard: [3,1]
- **Move 2**: Dragon: [1,1], Ogre: [1,1], Troll: [1,1], Wizard: [2,1]  
- **Move 3**: Dragon: [1,2], Wizard: [2,0]

**Success Criteria**: Creatures should move correctly through their sequences, respecting boundaries, and display after each move.
```

#### Step 3: Implement Battle Mechanics and Scoring

Add the combat system to your working movement code:

```
Implement the battle system and scoring for your arena. Build on your existing movement code:

**Battle Mechanics**:
- When multiple creatures move to the same cell, they battle
- Battle resolution: creature with highest power wins
- Winner earns points equal to the sum of ALL defeated creatures' power values
- ALL defeated creatures are immediately eliminated from the arena
- If multiple creatures have the same highest power, ALL battling creatures are eliminated
- Multiple separate battles can occur in the same round at different locations

**Enhanced Output Format** (optional but recommended):
For each movement round, display creature movements and battle results using this general format:

📍 Creatures that moved this round:
   🐉 Dragon → [0, 1]
   👺 Goblin → [0, 1]
   👹 Ogre → [1, 0]
   👿 Troll → [1, 2]
   🧙 Wizard → [3, 1]
⚔️  BATTLE RESULT at (0, 1):
   🏆 Winner: 🐉 Dragon (Power: 7) +3 points
   💀 Defeated:
      ☠️  👺 Goblin (Power: 3)

**Expected Battle Results**:
- **Move 1**: Dragon (7) defeats Goblin (3) at [0,1] → Dragon gains 3 points
- **Move 2**: Dragon (7) defeats Ogre (5) and Troll (4) at [1,1] → Dragon gains 9 more points (total: 12)
- **Move 3**: Dragon and Wizard survive, no battles

**Final Expected Scores**:
{
  '🐉 Dragon': 12,
  '👺 Goblin': 0,
  '👹 Ogre': 0,
  '👿 Troll': 0,
  '🧙 Wizard': 0
}

**Success Criteria**: Full battle simulation with correct battle resolution and final scores matching expected results.
```

#### Step 4: Add Testing and Polish

Enhance your working application with testing and production-ready features. No specific testing library is required, but you can update the prompt to use a language specific testing framework if you'd prefer.

```
Add comprehensive testing and polish to your completed battle simulation:

**Testing Requirements**:
- Create unit tests for all major functions (movement, battles, scoring) in a separate test file
- Test edge cases (boundary conditions, ties, single creatures)
- Ensure comprehensive test coverage
- Create a separate test file using your language's testing framework

**Code Quality Improvements**:
- Add comprehensive error handling and input validation
- Include documentation/comments for all functions
- Structure code with proper organization and modularity
- Add a demo script showing different battle scenarios

**Production Features**:
- Add the ability to run custom creature battles
- Include detailed console output and final battle results
- Handle edge cases gracefully (invalid input, empty battles, etc.)
- Format final scores display with emojis and proper styling

**Success Criteria**: Complete, tested, production-ready application with comprehensive test suite and clean, maintainable code structure.
```

### Expected Output

When your Agent Mode implementation is complete, running the application should produce output similar to the following. AI is non-deterministic and the code that is generated will depend upon the model used, so your results may vary.

```
Initial Board
🐉 ⬜️ 👺 ⬜️ ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
👹 ⬜️ 👿 ⬜️ ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
⬜️ 🧙 ⬜️ ⬜️ ⬜️
Scores: {
  '🐉 Dragon': 0,
  '👺 Goblin': 0,
  '👹 Ogre': 0,
  '👿 Troll': 0,
  '🧙 Wizard': 0
}
-----
Move 1
⬜️ 🤺 ⬜️ ⬜️ ⬜️
👹 ⬜️ ⬜️ 👿 ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
⬜️ 🧙 ⬜️ ⬜️ ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
Scores: {
  '🐉 Dragon': 3,
  '👺 Goblin': 0,
  '👹 Ogre': 0,
  '👿 Troll': 0,
  '🧙 Wizard': 0
}
-----
Move 2
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
⬜️ 🤺 ⬜️ ⬜️ ⬜️
⬜️ 🧙 ⬜️ ⬜️ ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
Scores: {
  '🐉 Dragon': 12,
  '👺 Goblin': 0,
  '👹 Ogre': 0,
  '👿 Troll': 0,
  '🧙 Wizard': 0
}
-----
Move 3
⬜️ ⬜️ 🐉 ⬜️ ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
🧙 ⬜️ ⬜️ ⬜️ ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
⬜️ ⬜️ ⬜️ ⬜️ ⬜️
Scores: {
  '🐉 Dragon': 12,
  '👺 Goblin': 0,
  '👹 Ogre': 0,
  '👿 Troll': 0,
  '🧙 Wizard': 0
}
-----
🏆 FINAL BATTLE RESULTS 🏆
{
  '🐉 Dragon': 12,
  '👺 Goblin': 0,
  '👹 Ogre': 0,
  '👿 Troll': 0,
  '🧙 Wizard': 0
}

The battle has concluded! May the strongest creature be victorious!
```
