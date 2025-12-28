class TrieNode:
    __slots__ = ("children", "value", "is_terminal")

    def __init__(self):
        self.children = {}
        self.value = None
        self.is_terminal = False


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def put(self, key, value):
        if not isinstance(key, str):
            raise TypeError("key must be a string")

        node = self.root
        for ch in key:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]

        node.is_terminal = True
        node.value = value
