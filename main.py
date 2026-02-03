from engine.nodes import compiled_graph, initialise
from clients.baml_adapter import adapter as b
from resumeMD import convert_resume_to_markdown


def run_from_resume(path: str):
    markdown = convert_resume_to_markdown(path)
    if not markdown:
        print("Markdown conversion failed")
        return

    projects = b.ExtractProjects(markdown)
    projects.sort(key=lambda x: getattr(x, "complexity", 0), reverse=True)

    state = initialise(projects)
    compiled_graph.invoke(state)


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python main.py <resume.pdf>")
    else:
        run_from_resume(sys.argv[1])
