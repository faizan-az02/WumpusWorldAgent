import random

def generateRandomWorld(rows=4, cols=4, wumpus_count=1, pit_count=3, gold_count=1):
    """
    Creates a random 4x4 Wumpus World with the given counts.
    (0,0) will be safe (no Wumpus, no Pit, no Gold).
    Returns a 2D list with:
      W = Wumpus
      P = Pit
      G = Gold
      . = Safe
    """
    # Initialize all cells as safe
    world = [['.' for _ in range(cols)] for _ in range(rows)]

    # Mark start
    world[0][0] = 'S'

    # Possible positions for hazards/gold exclude (0,0)
    all_positions = [(r, c) for r in range(rows) for c in range(cols) if not (r == 0 and c == 0)]
    random.shuffle(all_positions)

    # Place Wumpus
    wumpus_placed = 0
    i = 0
    while wumpus_placed < wumpus_count and i < len(all_positions):
        (r, c) = all_positions[i]
        if world[r][c] == '.':
            world[r][c] = 'W'
            wumpus_placed += 1
        i += 1

    # Place Pits
    pits_placed = 0
    while pits_placed < pit_count and i < len(all_positions):
        (r, c) = all_positions[i]
        if world[r][c] == '.':
            world[r][c] = 'P'
            pits_placed += 1
        i += 1

    # Place Gold
    gold_placed = 0
    while gold_placed < gold_count and i < len(all_positions):
        (r, c) = all_positions[i]
        if world[r][c] == '.':
            world[r][c] = 'G'
            gold_placed += 1
        i += 1

    return world

class WumpusAgent:
    def __init__(self, world):
        self.world = world
        self.rows = len(world)
        self.cols = len(world[0])

        # Start at (0,0)
        self.position = (0, 0)

        # Has the agent picked up gold?
        self.has_gold = False

        # Known world: '?' = Unknown, 'W' = Wumpus, 'P' = Pit,
        # 'G' = Gold, '.' = Safe, 'V' = Visited, '#' = Current
        self.known_world = [['?' for _ in range(self.cols)] for _ in range(self.rows)]
        self.known_world[0][0] = 'V'  # visited the start

        self.steps = 0  # up to 50 moves

    def inBounds(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols

    def getPercepts(self):
        """
        Look one block in each direction (up, down, left, right) from current position.
        Return a list of (r, c, symbol_in_world).
        """
        (r, c) = self.position
        dirs = [(r-1, c), (r+1, c), (r, c-1), (r, c+1)]
        random.shuffle(dirs)
        percepts = []
        for (nr, nc) in dirs:
            if self.inBounds(nr, nc):
                percepts.append((nr, nc, self.world[nr][nc]))
        return percepts

    def updateKnownWorld(self):
        """
        Update the known world based on the agent's percepts from adjacent squares.
        """
        percepts = self.getPercepts()
        for (nr, nc, symbol) in percepts:
            if symbol == 'P':
                self.known_world[nr][nc] = 'P'
            elif symbol == 'W':
                self.known_world[nr][nc] = 'W'
            elif symbol == 'G':
                self.known_world[nr][nc] = 'G'
            else:
                # 'S' or '.' => safe
                if self.known_world[nr][nc] not in ['V']:
                    self.known_world[nr][nc] = '.'

    def grabGold(self):
        """
        If there's gold at the agent's current position, pick it up.
        """
        (r, c) = self.position
        if self.world[r][c] == 'G':
            self.has_gold = True
            self.world[r][c] = '.'
            print(">>> Action: Grab Gold (G). Agent now has the gold!")
        else:
            print(">>> Action: Grab Gold attempted, but no gold here.")

    def printKnownWorld(self, title):
        """
        Print the known world.
        Mark the current position with '#'.
        """
        print(f"\n{title}")
        (cur_r, cur_c) = self.position
        for r in range(self.rows):
            row_repr = []
            for c in range(self.cols):
                if (r, c) == (cur_r, cur_c):
                    row_repr.append('#')  # current position
                else:
                    row_repr.append(self.known_world[r][c])
            print(" ".join(row_repr))

    def returnToStart(self):
        """
        Once gold is found, attempt BFS to find the shortest path to (0,0).
        Only squares that are not known W or P are traversable.
        """
        if self.position == (0, 0):
            return True  # already at start

        start_pos = self.position
        queue = [(start_pos, [])]  # (position, path-to-this-position)
        visited_local = set([start_pos])
        front_idx = 0

        while front_idx < len(queue):
            pos, path = queue[front_idx]
            front_idx += 1

            if pos == (0, 0):
                # reconstruct the path
                for step in path:
                    self.moveTo(step[0], step[1])
                    self.printKnownWorld("Known World (Returning to Start)")
                    input("Press Enter to continue...")
                return True

            (r, c) = pos
            # neighbors
            for (nr, nc) in [(r-1,c),(r+1,c),(r,c-1),(r,c+1)]:
                if self.inBounds(nr, nc) and (nr, nc) not in visited_local:
                    if self.known_world[nr][nc] not in ['W','P']:
                        visited_local.add((nr,nc))
                        queue.append(((nr,nc), path+[(nr,nc)]))

        return False  # no path found

    def moveTo(self, new_r, new_c):
        """
        Move agent to (new_r, new_c). Mark it visited.
        """
        self.position = (new_r, new_c)
        self.known_world[new_r][new_c] = 'V'
        print(f">>> Action: Move to ({new_r},{new_c}).")

    def chooseMove(self):
      """
      Agent chooses the next block to move based on priority:
        1) 'G' => gold (highest priority)
        2) '.' => unvisited safe
        3) '?' => unknown
        4) 'V' => visited (lowest priority)
      Exclude blocks known to be 'W' or 'P'.
      Returns (r, c) or None if no moves are available.
      """
      (r, c) = self.position
      candidates = [(r-1, c), (r+1, c), (r, c-1), (r, c+1)]

      gold_list = []
      dot_list = []
      question_list = []
      visited_list = []

      for (nr, nc) in candidates:
          if self.inBounds(nr, nc):
              val = self.known_world[nr][nc]
              # Skip squares known to be Wumpus or Pit
              if val in ['W', 'P']:
                  continue

              # Sort neighbors by categories
              if val == 'G':
                  gold_list.append((nr, nc))
              elif val == '.':
                  dot_list.append((nr, nc))
              elif val == '?':
                  question_list.append((nr, nc))
              elif val == 'V':
                  visited_list.append((nr, nc))

      # Priority order: G -> . -> ? -> V
      if gold_list:
          return random.choice(gold_list)
      elif dot_list:
          return random.choice(dot_list)
      elif question_list:
          return random.choice(question_list)
      elif visited_list:
          return random.choice(visited_list)
      else:
          return None

    def step(self):
        """
        Execute one "step":
         1) Update known world from percepts.
         2) Print known world "BEFORE MOVE".
         3) If there's gold here, pick it up -> BFS return to start -> end.
         4) Otherwise, choose next move (prioritize '.' > '?' > 'V').
         5) Move there, print known world "AFTER MOVE".
         6) If no moves => fail.
        Returns False if we are done, True otherwise.
        """
        self.steps += 1

        # Update knowledge from current position
        self.updateKnownWorld()

        # Print known world before move
        print(f"\n--- Step {self.steps} ---")
        print(f"Current Position: {self.position}")
        self.printKnownWorld("Known World (Before Move)")

        # If gold is at our current position, attempt to grab and return
        (r, c) = self.position
        if self.world[r][c] == 'G':
            self.grabGold()
            # BFS back to (0,0)
            success = self.returnToStart()
            if success and self.position == (0,0):
                print("\n>>> Success: Found gold and returned to (0,0) safely!")
            else:
                print("\n>>> Failure: Could not return safely to (0,0) after grabbing gold.")
            return False

        # Choose next move
        next_pos = self.chooseMove()
        if not next_pos:
            print(">>> No safe / unknown moves left. Doing Nothing -> FAIL.")
            return False

        # Perform the move
        self.moveTo(next_pos[0], next_pos[1])
        self.printKnownWorld("Known World (After Move)")
        input("Press Enter to continue...")

        # Step limit check
        if self.steps >= 50:
            print(">>> Step limit (50) reached. Stopping.")
            return False

        return True

    def run(self):
        """
        Main loop: keep stepping until done (success/fail) or out of steps.
        """
        running = True
        while running:
            running = self.step()

def main():
    # Generate a random 4x4 Wumpus World
    world = generateRandomWorld()

    print("- Random Map -")
    for row in world:
        print(" ".join(row))
    print("\n- Symbols - \n'S': Start \n'#': Current \n'W': Wumpus \n'P': Pit \n'G': Gold \n'.': Safe")

    # Create the agent
    agent = WumpusAgent(world)

    # Run
    agent.run()

if __name__ == "__main__":
    main()