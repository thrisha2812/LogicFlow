import json

from tree_sitter import Language, Node, Parser, Tree


def get_language(language_name: str) -> Language:
    """Dynamically loads the tree-sitter language grammar."""
    lang = language_name.lower()
    try:
        if lang == "python":
            import tree_sitter_python as tspython
            return Language(tspython.language(), "python")
        elif lang == "c":
            import tree_sitter_c as tsc
            return Language(tsc.language(), "c")
        elif lang == "cpp":
            import tree_sitter_cpp as tscpp
            return Language(tscpp.language(), "cpp")
        elif lang == "java":
            import tree_sitter_java as tsjava
            return Language(tsjava.language(), "java")
        else:
            raise ValueError(f"Language '{language_name}' is not supported.")
    except ImportError as e:
        raise ImportError(f"Missing grammar for {language_name}.") from e


def parse_code(source_code: str, language: Language) -> Tree:
    parser = Parser()
    parser.set_language(language)
    source_bytes = bytes(source_code, "utf8")
    return parser.parse(source_bytes)


def find_function_name(target_node: Node, source_bytes: bytes) -> str:
    """Extracts function name deeply from a node using standard AST forms."""
    
    # Search for exactly identifier or name
    def search_identifier(node: Node) -> str | None:
        if node.type in ("identifier", "name"):
            return source_bytes[node.start_byte:node.end_byte].decode("utf8")
            
        for child in node.children:
            # Skip argument block parameters
            if child.type in ("block", "compound_statement", "parameter_list", "formal_parameters", "parameters"):
                continue
            res = search_identifier(child)
            if res:
                return res
        return None

    name = search_identifier(target_node)
    if name:
        return name

    # Fallback scope
    if target_node.type in ("module", "translation_unit", "program"):
        return "<module_scope>"
    return f"<{target_node.type}>"


def find_function_node(root_node: Node, error_line: int) -> Node:
    target_row = error_line - 1
    candidate_nodes = []
    
    function_types = {
        "function_definition", "method_declaration", "method_definition", 
        "function_declaration", "arrow_function", "class_definition",
        "constructor_declaration"
    }

    def traverse(node: Node):
        start_row = node.start_point[0]
        end_row = node.end_point[0]
        
        if start_row <= target_row <= end_row:
            if node.type in function_types or node.type in ("module", "translation_unit", "program"):
                candidate_nodes.append(node)
            for child in node.children:
                traverse(child)

    traverse(root_node)
    
    if not candidate_nodes:
        return root_node
        
    funcs_only = [n for n in candidate_nodes if n.type not in ("module", "translation_unit", "program")]
    search_space = funcs_only if funcs_only else candidate_nodes
    
    best_candidate = search_space[0]
    min_size = float('inf')
    
    for candidate in search_space:
        size = candidate.end_point[0] - candidate.start_point[0]
        if size < min_size:
            min_size = size
            best_candidate = candidate
            
    return best_candidate


def extract_function_with_context(
    source_code: str, 
    error_line: int, 
    language_name: str,
    context_lines: int = 5
) -> str:
    language = get_language(language_name)
    tree = parse_code(source_code, language)
    target_node = find_function_node(tree.root_node, error_line)
    
    start_row = target_node.start_point[0]
    end_row = target_node.end_point[0]
    
    start_line_1_based = start_row + 1
    end_line_1_based = end_row + 1
    
    source_bytes = bytes(source_code, "utf8")
    start_byte = target_node.start_byte
    end_byte = target_node.end_byte
    
    function_string = source_bytes[start_byte:end_byte].decode("utf8")
    
    lines = source_code.split('\n')
    context_start = max(0, start_row - context_lines)
    context_end = min(len(lines), end_row + 1 + context_lines)
    
    combined_content = []
    
    if context_start < start_row:
        combined_content.append('\n'.join(lines[context_start:start_row]))
        
    combined_content.append(function_string)
    
    if end_row + 1 < context_end:
        combined_content.append('\n'.join(lines[end_row + 1:context_end]))
        
    final_code_with_context = '\n'.join(combined_content)
    
    func_name = find_function_name(target_node, source_bytes)

    result_dict = {
        "function_name": func_name,
        "start_line": start_line_1_based,
        "end_line": end_line_1_based,
        "error_line": error_line,
        "code_with_context": final_code_with_context
    }
    
    return json.dumps(result_dict, indent=4)
