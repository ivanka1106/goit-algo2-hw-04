from trie import Trie


class _RevNode:
    __slots__ = ("children", "pass_count")

    def __init__(self):
        self.children = {}
        self.pass_count = 0  # скільки слів проходять через цей вузол (унікальні слова)


class Homework(Trie):
    def __init__(self):
        super().__init__()
        self._rev_root = _RevNode()
        self._prefix_count = {}   # prefix -> count of words having this prefix
        self._keys = set()        # унікальні ключі (слова), щоб не подвоювати лічильники
        self._total_words = 0

    def put(self, key, value):
        # Перевірка типу згідно тех. умов
        if not isinstance(key, str):
            raise TypeError("key must be a string")

        is_new = key not in self._keys

        # викликаємо базовий put, щоб слово реально було в Trie
        super().put(key, value)

        # індексацію робимо лише для нового слова (щоб повторний put не ламав статистику)
        if is_new:
            self._keys.add(key)
            self._total_words += 1
            self._index_prefixes(key)
            self._index_suffixes(key)

    def _index_prefixes(self, word: str) -> None:
        prefix = ""
        for ch in word:
            prefix += ch
            self._prefix_count[prefix] = self._prefix_count.get(prefix, 0) + 1

    def _index_suffixes(self, word: str) -> None:
        node = self._rev_root
        for ch in reversed(word):
            if ch not in node.children:
                node.children[ch] = _RevNode()
            node = node.children[ch]
            node.pass_count += 1

    def has_prefix(self, prefix) -> bool:
        if not isinstance(prefix, str):
            raise TypeError("prefix must be a string")

        # порожній префікс: True якщо є хоча б одне слово
        if prefix == "":
            return self._total_words > 0

        return self._prefix_count.get(prefix, 0) > 0

    def count_words_with_suffix(self, pattern) -> int:
        if not isinstance(pattern, str):
            raise TypeError("pattern must be a string")

        # порожній суфікс: підходять всі слова
        if pattern == "":
            return self._total_words

        node = self._rev_root
        for ch in reversed(pattern):
            if ch not in node.children:
                return 0
            node = node.children[ch]
        return int(node.pass_count)


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # Перевірка кількості слів, що закінчуються на заданий суфікс
    assert trie.count_words_with_suffix("e") == 1  # apple
    assert trie.count_words_with_suffix("ion") == 1  # application
    assert trie.count_words_with_suffix("a") == 1  # banana
    assert trie.count_words_with_suffix("at") == 1  # cat

    # Перевірка наявності префікса
    assert trie.has_prefix("app") is True  # apple, application
    assert trie.has_prefix("bat") is False
    assert trie.has_prefix("ban") is True  # banana
    assert trie.has_prefix("ca") is True  # cat

    print("All tests passed ✅")
