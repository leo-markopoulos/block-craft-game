from typing import List
import random

class Tree:
    def __init__(self, position: tuple, height: int, leaf_density: int):
        self.position = position
        self.height = height
        self.leaf_density = leaf_density

    def generate_tree_structure(self) -> List[tuple]:
        """Generate the structure of the tree as a list of block positions."""
        tree_blocks = []
        x, y, z = self.position

        # Generate trunk
        for h in range(self.height):
            tree_blocks.append((x, y + h, z))

        # Generate leaves
        for h in range(self.height - 1, self.height + 2):
            for dx in range(-self.leaf_density, self.leaf_density + 1):
                for dz in range(-self.leaf_density, self.leaf_density + 1):
                    if abs(dx) + abs(dz) <= self.leaf_density:
                        tree_blocks.append((x + dx, y + h, z + dz))

        return tree_blocks


class TreeGenerator:
    def __init__(self, world):
        self.world = world

    def generate_trees(self, num_trees: int):
        """Generate a specified number of trees in the world."""
        for _ in range(num_trees):
            x = random.randint(0, self.world.width - 1)
            z = random.randint(0, self.world.depth - 1)
            y = self.world.get_ground_height(x, z)

            # Random height and leaf density
            height = random.randint(4, 8)
            leaf_density = random.randint(1, 2)

            tree = Tree(position=(x, y, z), height=height, leaf_density=leaf_density)
            tree_blocks = tree.generate_tree_structure()

            for block in tree_blocks:
                self.world.set_block(block, 'tree')  # Assuming 'tree' is a valid block type in the world
