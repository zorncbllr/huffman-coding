import heapq

# note: run 'pip install prettytable' in the terminal first.
from prettytable import PrettyTable

class Node:
    def __init__(self, freq, char=None, left=None, right=None):
        self.freq = freq
        self.char = char
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.freq < other.freq

frequency = {}

def build_huffman_tree(text):
    if not text:
        return None

    for ch in text:
        frequency[ch] = frequency.get(ch, 0) + 1

    heap = [Node(freq, char=char) for char, freq in frequency.items()]
    heapq.heapify(heap)

    if len(heap) == 1:
        node = heap[0]
        return Node(node.freq, left=node)

    while len(heap) > 1:
        node1 = heapq.heappop(heap)
        node2 = heapq.heappop(heap)
        merged = Node(node1.freq + node2.freq, left=node2, right=node1)
        heapq.heappush(heap, merged)

    return heap[0]

def build_codes(node, prefix="", code_map=None):
    if code_map is None:
        code_map = {}
    if node is None:
        return code_map

    if node.char is not None:
        code_map[node.char] = prefix or "1"
    else:
        build_codes(node.left, prefix + "1", code_map)
        build_codes(node.right, prefix + "0", code_map)
    return code_map

def display_table(frequency, codes):
    table = PrettyTable(["Character", "Frequency", "Code", "Length"])
    for char, freq in sorted(frequency.items(), key=lambda x: -x[1]):
        display_char = "(space)" if char == " " else repr(char)[1:-1]
        table.add_row([display_char, freq, codes[char], len(codes[char])])
    print(table)

def huffman_encoding(text):
    if text == "":
        return "", None

    root = build_huffman_tree(text)
    codes = build_codes(root)
    encoded_text = "".join(codes[ch] for ch in text)
    return encoded_text, root, codes

def huffman_decoding(encoded_text, root):
    if not encoded_text or root is None:
        return ""

    decoded_text = ""
    node = root

    if root.left is None and root.right is None:
        return root.char * len(encoded_text)

    for bit in encoded_text:
        node = node.left if bit == '1' else node.right

        if node.char is not None:
            decoded_text += node.char
            node = root

    return decoded_text

def calculate_table_size(codes):
    size = 0
    for _, code in codes.items():
        size += 8
        size += len(code)
    return size
    

def print_huffman_tree(node, prefix="", is_left=True, is_root=True):
    if node is None:
        return

    if node.char:
        if node.char == " ":
            display_char = "(space)"
        elif node.char == "\n":
            display_char = "\\n"
        elif node.char == "\t":
            display_char = "\\t"
        else:
            display_char = repr(node.char)[1:-1]
    else:
        display_char = "*" 

    if is_root:
        print(f"{display_char} ({node.freq})")
    else:
        print(f"{prefix}{'¹├── ' if is_left else '⁰└── '}{display_char} ({node.freq})")

    if is_root:
        child_prefix = ""
    else:
        child_prefix = prefix + (" │   " if is_left and node.left and node.right else "     ")

    if node.left and node.right:
        print_huffman_tree(node.left, child_prefix, True, False)
        print_huffman_tree(node.right, child_prefix, False, False)
    elif node.left: 
        print_huffman_tree(node.left, prefix + "    ", True, False)
    elif node.right: 
        print_huffman_tree(node.right, prefix + "    ", True, False)


def read_text_file(file_path):
    with open(file_path, 'r') as file:
        return file.read()


if __name__ == "__main__":
    text = read_text_file('input-text.txt')

    encoded, tree, codes = huffman_encoding(text)

    print("\nHuffman Table:\n")

    display_table(frequency, codes)

    print("\nHuffman Tree:\n")

    print_huffman_tree(tree)

    original_size_bits = len(text) * 8
    print("\n\nSize of original text (in bits):", original_size_bits)

    encoded_size_bits = len(encoded)
    print("Size of encoded text (in bits):", encoded_size_bits)

    table_size_bits = calculate_table_size(codes)
    total_compressed_size = encoded_size_bits + table_size_bits

    print("Size of the Huffman table (in bits):", table_size_bits)
    print("Total size of compressed file (encoded text + table):", total_compressed_size)

    print("Diff between original and compressed size (in bits):", original_size_bits - total_compressed_size)

    decoded = huffman_decoding(encoded, tree)
    decoded_size_bits = len(decoded) * 8
    print("Size of decoded text (in bits):", decoded_size_bits)
